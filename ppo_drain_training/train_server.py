from __future__ import annotations

import argparse
import csv
import json
import math
import random
import threading
from collections import defaultdict
from concurrent import futures
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import grpc
import gymnasium as gym
import numpy as np
import torch
import torch.nn.functional as F
from google.protobuf.json_format import MessageToDict
from gymnasium import spaces
from stable_baselines3 import PPO

import dispatch_pb2
import dispatch_pb2_grpc


OBS_DIM = 29
ACTION_COUNT = 4

MAX_TRAVEL_TIME = 600.0
MAX_QUEUE_SIZE = 20.0
MAX_INCOMING = 20.0
MAX_WAIT_TIME = 3000.0
MAX_EMPTY_SPOT = 10.0
MAX_LOCATION_ID = 3.0
GRADE_GAP_SCALE = 0.05


@dataclass(frozen=True)
class TrainConfig:
    gamma_per_minute: float = 0.995
    gae_lambda_per_minute: float = 0.97
    learning_rate: float = 3e-4
    clip_range: float = 0.2
    entropy_coef: float = 0.01
    value_coef: float = 0.5
    max_grad_norm: float = 0.5
    update_epochs: int = 10
    minibatch_size: int = 64
    target_kl: float = 0.03


@dataclass
class TransitionRecord:
    episode_id: str
    decision_id: int
    truck_id: int
    truck_sequence: int
    policy_version: int
    obs: np.ndarray
    action_mask: np.ndarray
    action: int
    old_log_prob: float
    old_value: float
    reward: float
    next_obs: np.ndarray
    next_action_mask: np.ndarray
    delta_time_min: float
    terminated: bool
    truncated: bool
    next_value: float = 0.0
    advantage: float = 0.0
    return_value: float = 0.0


class PolicyOnlyEnv(gym.Env):
    """Only supplies spaces when a fresh SB3 PPO policy must be created."""

    metadata = {}

    def __init__(self) -> None:
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(OBS_DIM,), dtype=np.float32
        )
        self.action_space = spaces.Discrete(ACTION_COUNT)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        return np.zeros(OBS_DIM, dtype=np.float32), {}

    def step(self, action):
        raise RuntimeError("PolicyOnlyEnv is not stepped; AnyLogic supplies transitions")


def flatten_observation(obs_msg) -> np.ndarray:
    raw = [
        obs_msg.global_state.grade_gap,
        obs_msg.global_state.crusher_ore_tons_norm,
        obs_msg.global_state.progress,
        obs_msg.global_state.waiting_time,
        obs_msg.ego_truck.current_location_id,
    ]

    if len(obs_msg.load_sites) != 4:
        raise ValueError(f"expected 4 load sites, got {len(obs_msg.load_sites)}")
    if len(obs_msg.dump_sites) != 2:
        raise ValueError(f"expected 2 dump sites, got {len(obs_msg.dump_sites)}")

    load_sites = sorted(obs_msg.load_sites, key=lambda x: x.site_id)
    dump_sites = sorted(obs_msg.dump_sites, key=lambda x: x.site_id)

    if [x.site_id for x in load_sites] != list(range(4)):
        raise ValueError("load site ids must be exactly 0,1,2,3")
    if [x.site_id for x in dump_sites] != list(range(2)):
        raise ValueError("dump site ids must be exactly 0,1")

    for site in load_sites:
        raw.extend(
            [
                site.travel_time,
                site.queue_size,
                site.incoming_trucks,
                site.grade,
                float(site.busy),
            ]
        )

    for site in dump_sites:
        raw.extend([site.queue_size, site.empty_spot_count])

    result = np.asarray(raw, dtype=np.float32)
    if result.shape != (OBS_DIM,):
        raise ValueError(f"expected observation shape ({OBS_DIM},), got {result.shape}")
    if not np.isfinite(result).all():
        raise ValueError("raw observation contains NaN or Inf")
    return result


def normalize_observation(raw: np.ndarray) -> np.ndarray:
    norm = [
        float(np.clip(raw[0] / GRADE_GAP_SCALE, -1.0, 1.0)),
        float(np.clip(raw[1], 0.0, 10.0)),
        float(np.clip(raw[2], 0.0, 1.5)),
        float(np.clip(raw[3] / MAX_WAIT_TIME, 0.0, 1.0)),
        float(np.clip(raw[4] / MAX_LOCATION_ID, 0.0, 1.0)),
    ]

    idx = 5
    for _ in range(4):
        norm.extend(
            [
                float(np.clip(raw[idx] / MAX_TRAVEL_TIME, 0.0, 1.0)),
                float(np.clip(raw[idx + 1] / MAX_QUEUE_SIZE, 0.0, 1.0)),
                float(np.clip(raw[idx + 2] / MAX_INCOMING, 0.0, 1.0)),
                float(np.clip(raw[idx + 3], 0.0, 1.0)),
                float(raw[idx + 4]),
            ]
        )
        idx += 5

    for _ in range(2):
        norm.extend(
            [
                float(np.clip(raw[idx] / MAX_QUEUE_SIZE, 0.0, 1.0)),
                float(np.clip(raw[idx + 1] / MAX_EMPTY_SPOT, 0.0, 1.0)),
            ]
        )
        idx += 2

    result = np.asarray(norm, dtype=np.float32)
    if result.shape != (OBS_DIM,) or not np.isfinite(result).all():
        raise ValueError("normalized observation is invalid")
    return result


def parse_observation(obs_msg) -> np.ndarray:
    return normalize_observation(flatten_observation(obs_msg))


def parse_mask(mask_msg) -> np.ndarray:
    values = list(mask_msg.valid_actions)
    if not values:
        values = [True] * ACTION_COUNT
    if len(values) != ACTION_COUNT:
        raise ValueError(f"expected action mask length 4, got {len(values)}")
    result = np.asarray(values, dtype=np.bool_)
    if not result.any():
        raise ValueError("action mask contains no valid action")
    return result


def load_or_create_model(
    model_path: str | None,
    device: str,
    cfg: TrainConfig,
    seed: int,
) -> PPO:
    env = PolicyOnlyEnv()
    if model_path:
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(path)
        model = PPO.load(path, env=env, device=device)
    else:
        model = PPO(
            "MlpPolicy",
            env,
            learning_rate=cfg.learning_rate,
            gamma=cfg.gamma_per_minute,
            gae_lambda=cfg.gae_lambda_per_minute,
            clip_range=cfg.clip_range,
            ent_coef=cfg.entropy_coef,
            vf_coef=cfg.value_coef,
            max_grad_norm=cfg.max_grad_norm,
            n_steps=256,
            batch_size=cfg.minibatch_size,
            n_epochs=cfg.update_epochs,
            device=device,
            seed=seed,
            verbose=0,
        )

    if model.observation_space.shape != (OBS_DIM,):
        raise ValueError(f"model observation shape must be ({OBS_DIM},)")
    if getattr(model.action_space, "n", None) != ACTION_COUNT:
        raise ValueError(f"model action count must be {ACTION_COUNT}")

    for group in model.policy.optimizer.param_groups:
        group["lr"] = cfg.learning_rate
    return model


class PPOTrainingCore:
    def __init__(
        self,
        model: PPO,
        cfg: TrainConfig,
        output_dir: Path,
        transition_log: Path,
        metrics_log: Path,
        curve_file: Path | None,
        policy_version: int,
    ) -> None:
        self.model = model
        self.cfg = cfg
        self.output_dir = output_dir
        self.transition_log = transition_log
        self.metrics_log = metrics_log
        self.curve_file = curve_file
        self.policy_version = policy_version
        self.update_count = 0
        self.update_in_progress = False
        self.buffer: list[TransitionRecord] = []
        self.seen_keys: set[tuple[str, int]] = set()
        self.lock = threading.RLock()

        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.transition_log.parent.mkdir(parents=True, exist_ok=True)
        self.metrics_log.parent.mkdir(parents=True, exist_ok=True)
        if self.curve_file is not None:
            self.curve_file.parent.mkdir(parents=True, exist_ok=True)
        self.update_count = self._load_update_count()

    def _load_update_count(self) -> int:
        if not self.metrics_log.exists() or self.metrics_log.stat().st_size == 0:
            return 0
        try:
            with self.metrics_log.open("r", encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            return max((int(row["update"]) for row in rows), default=0)
        except (KeyError, TypeError, ValueError, OSError) as exc:
            print(f"[METRICS_WARNING] could not resume update count: {exc}")
            return 0

    def _record_training_metrics(
        self,
        episode_id: str,
        old_version: int,
        new_version: int,
        records: list[TransitionRecord],
        metrics: dict[str, float],
    ) -> None:
        rewards = np.asarray([record.reward for record in records], dtype=np.float64)
        row = {
            "update": self.update_count,
            "episode_id": episode_id,
            "old_policy_version": old_version,
            "new_policy_version": new_version,
            "transition_count": len(records),
            "reward_sum": float(rewards.sum()),
            "reward_mean": float(rewards.mean()),
            "reward_std": float(rewards.std()),
            "reward_min": float(rewards.min()),
            "reward_max": float(rewards.max()),
            "policy_loss": metrics["policy_loss"],
            "value_loss": metrics["value_loss"],
            "entropy": metrics["entropy"],
            "approx_kl": metrics["approx_kl"],
            "clip_fraction": metrics["clip_fraction"],
        }

        write_header = not self.metrics_log.exists() or self.metrics_log.stat().st_size == 0
        with self.metrics_log.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(row))
            if write_header:
                writer.writeheader()
            writer.writerow(row)

        if self.curve_file is not None:
            try:
                self._plot_training_curves()
            except Exception as exc:
                print(f"[CURVE_WARNING] failed to update {self.curve_file}: {exc}")

    def _plot_training_curves(self) -> None:
        # Import lazily so the training server can still run with --no-plot when
        # matplotlib is not installed.
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        with self.metrics_log.open("r", encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        if not rows:
            return

        updates = np.asarray([int(row["update"]) for row in rows])

        def values(name: str) -> np.ndarray:
            return np.asarray([float(row[name]) for row in rows], dtype=np.float64)

        fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
        axes[0, 0].plot(updates, values("reward_sum"), marker="o", label="sum")
        axes[0, 0].plot(updates, values("reward_mean"), marker=".", label="mean")
        axes[0, 0].set_title("Rollout reward")
        axes[0, 0].legend()

        axes[0, 1].plot(updates, values("policy_loss"), marker=".", label="policy")
        axes[0, 1].plot(updates, values("value_loss"), marker=".", label="value")
        axes[0, 1].set_title("PPO losses")
        axes[0, 1].legend()

        axes[1, 0].plot(updates, values("entropy"), marker=".")
        axes[1, 0].set_title("Policy entropy")

        axes[1, 1].plot(updates, values("approx_kl"), marker=".", label="approx KL")
        axes[1, 1].plot(
            updates, values("clip_fraction"), marker=".", label="clip fraction"
        )
        axes[1, 1].set_title("PPO diagnostics")
        axes[1, 1].legend()

        for axis in axes.flat:
            axis.set_xlabel("Policy update")
            axis.grid(alpha=0.25)

        fig.suptitle("DRL training curves")
        fig.savefig(self.curve_file, dpi=150)
        plt.close(fig)

    @property
    def device(self) -> torch.device:
        return self.model.policy.device

    def _policy_outputs(
        self, obs: torch.Tensor, masks: torch.Tensor
    ) -> tuple[torch.distributions.Categorical, torch.Tensor]:
        policy = self.model.policy
        features = policy.extract_features(obs)

        if isinstance(features, tuple):
            pi_features, vf_features = features
            latent_pi = policy.mlp_extractor.forward_actor(pi_features)
            latent_vf = policy.mlp_extractor.forward_critic(vf_features)
        else:
            latent_pi, latent_vf = policy.mlp_extractor(features)

        logits = policy.action_net(latent_pi)
        if logits.shape[-1] != ACTION_COUNT:
            raise RuntimeError(f"policy produced {logits.shape[-1]} actions")
        masked_logits = logits.masked_fill(~masks, -1e9)
        distribution = torch.distributions.Categorical(logits=masked_logits)
        values = policy.value_net(latent_vf).flatten()
        return distribution, values

    def decide(self, request) -> dispatch_pb2.DispatchResponse:
        with self.lock, torch.no_grad():
            if self.update_in_progress:
                raise RuntimeError("policy update is in progress")
            if request.expected_policy_version != self.policy_version:
                raise ValueError(
                    f"policy version mismatch: expected={request.expected_policy_version}, "
                    f"actual={self.policy_version}"
                )

            obs = parse_observation(request.obs)
            mask = parse_mask(request.action_mask)
            obs_t = torch.as_tensor(obs, device=self.device).reshape(1, -1)
            mask_t = torch.as_tensor(mask, device=self.device).reshape(1, -1)
            distribution, values = self._policy_outputs(obs_t, mask_t)

            if request.deterministic:
                action_t = torch.argmax(distribution.logits, dim=-1)
            else:
                action_t = distribution.sample()

            log_prob_t = distribution.log_prob(action_t)
            action = int(action_t.item())
            log_prob = float(log_prob_t.item())
            value = float(values.item())

            if not math.isfinite(log_prob) or not math.isfinite(value):
                raise RuntimeError("policy produced a non-finite result")

            return dispatch_pb2.DispatchResponse(
                target_load_site_id=action,
                raw_action=action,
                log_prob=log_prob,
                value=value,
                policy_version=self.policy_version,
                episode_id=request.episode_id,
                decision_id=request.decision_id,
                truck_id=request.truck_id,
                truck_sequence=request.truck_sequence,
                mask_applied=not bool(mask.all()),
                error_code="OK",
            )

    def _validate_transition(self, msg) -> TransitionRecord:
        if not msg.episode_id:
            raise ValueError("episode_id is required")
        if msg.decision_id <= 0 or msg.truck_sequence <= 0:
            raise ValueError("decision_id and truck_sequence must be positive")
        if msg.policy_version != self.policy_version:
            raise ValueError(
                f"transition policy={msg.policy_version}, current policy={self.policy_version}"
            )
        if msg.action < 0 or msg.action >= ACTION_COUNT:
            raise ValueError(f"invalid action {msg.action}")
        if msg.delta_time_min <= 0 or not math.isfinite(msg.delta_time_min):
            raise ValueError("delta_time_min must be positive and finite")

        numeric = [msg.old_log_prob, msg.old_value, msg.reward]
        if not all(math.isfinite(x) for x in numeric):
            raise ValueError("transition contains non-finite scalar values")

        obs = parse_observation(msg.obs)
        next_obs = parse_observation(msg.next_obs)
        mask = parse_mask(msg.action_mask)
        next_mask = parse_mask(msg.next_action_mask)
        if not bool(mask[msg.action]):
            raise ValueError("executed action is invalid under action_mask")

        return TransitionRecord(
            episode_id=msg.episode_id,
            decision_id=int(msg.decision_id),
            truck_id=int(msg.truck_id),
            truck_sequence=int(msg.truck_sequence),
            policy_version=int(msg.policy_version),
            obs=obs,
            action_mask=mask,
            action=int(msg.action),
            old_log_prob=float(msg.old_log_prob),
            old_value=float(msg.old_value),
            reward=float(msg.reward),
            next_obs=next_obs,
            next_action_mask=next_mask,
            delta_time_min=float(msg.delta_time_min),
            terminated=bool(msg.terminated),
            truncated=bool(msg.truncated),
        )

    def submit_transition(self, msg) -> int:
        with self.lock:
            if self.update_in_progress:
                raise RuntimeError("cannot submit while update is in progress")

            key = (msg.episode_id, int(msg.decision_id))
            if key in self.seen_keys:
                raise ValueError(f"duplicate transition {key}")

            record = self._validate_transition(msg)
            self.buffer.append(record)
            self.seen_keys.add(key)

            payload = MessageToDict(
                msg,
                preserving_proto_field_name=True,
                use_integers_for_enums=True,
            )
            with self.transition_log.open("a", encoding="utf-8") as file:
                file.write(json.dumps(payload, ensure_ascii=False) + "\n")
            return len(self.buffer)

    def _compute_old_next_values(self, records: list[TransitionRecord]) -> None:
        self.model.policy.set_training_mode(False)
        with torch.no_grad():
            for start in range(0, len(records), 1024):
                part = records[start : start + 1024]
                obs = torch.as_tensor(
                    np.stack([x.next_obs for x in part]), device=self.device
                )
                masks = torch.as_tensor(
                    np.stack([x.next_action_mask for x in part]), device=self.device
                )
                _, values = self._policy_outputs(obs, masks)
                for record, value in zip(part, values.cpu().numpy()):
                    record.next_value = float(value)

    def _compute_advantages(self, records: list[TransitionRecord]) -> None:
        self._compute_old_next_values(records)
        groups: dict[tuple[str, int], list[TransitionRecord]] = defaultdict(list)
        for record in records:
            groups[(record.episode_id, record.truck_id)].append(record)

        for chain in groups.values():
            chain.sort(key=lambda x: x.truck_sequence)
            next_gae = 0.0
            for index in range(len(chain) - 1, -1, -1):
                record = chain[index]
                gamma_dt = self.cfg.gamma_per_minute ** record.delta_time_min
                lambda_dt = self.cfg.gae_lambda_per_minute ** record.delta_time_min
                bootstrap = 0.0 if record.terminated else record.next_value
                delta = record.reward + gamma_dt * bootstrap - record.old_value

                has_next_in_batch = index < len(chain) - 1
                continue_gae = (
                    has_next_in_batch
                    and not record.terminated
                    and not record.truncated
                )
                record.advantage = delta
                if continue_gae:
                    record.advantage += gamma_dt * lambda_dt * next_gae
                record.return_value = record.advantage + record.old_value
                next_gae = record.advantage

    def _train_minibatch(
        self,
        obs: torch.Tensor,
        masks: torch.Tensor,
        actions: torch.Tensor,
        old_log_probs: torch.Tensor,
        advantages: torch.Tensor,
        returns: torch.Tensor,
    ) -> dict[str, float]:
        distribution, values = self._policy_outputs(obs, masks)
        log_probs = distribution.log_prob(actions)
        entropy = distribution.entropy().mean()

        ratio = torch.exp(log_probs - old_log_probs)
        unclipped = advantages * ratio
        clipped = advantages * torch.clamp(
            ratio, 1.0 - self.cfg.clip_range, 1.0 + self.cfg.clip_range
        )
        policy_loss = -torch.min(unclipped, clipped).mean()
        value_loss = F.mse_loss(values, returns)
        loss = (
            policy_loss
            + self.cfg.value_coef * value_loss
            - self.cfg.entropy_coef * entropy
        )

        optimizer = self.model.policy.optimizer
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(
            self.model.policy.parameters(), self.cfg.max_grad_norm
        )
        optimizer.step()

        with torch.no_grad():
            log_ratio = log_probs - old_log_probs
            approx_kl = ((torch.exp(log_ratio) - 1.0) - log_ratio).mean()
            clip_fraction = (
                (torch.abs(ratio - 1.0) > self.cfg.clip_range).float().mean()
            )

        return {
            "policy_loss": float(policy_loss.item()),
            "value_loss": float(value_loss.item()),
            "entropy": float(entropy.item()),
            "approx_kl": float(approx_kl.item()),
            "clip_fraction": float(clip_fraction.item()),
        }

    def _ppo_update(self, records: list[TransitionRecord]) -> dict[str, float]:
        self._compute_advantages(records)

        obs = torch.as_tensor(np.stack([x.obs for x in records]), device=self.device)
        masks = torch.as_tensor(
            np.stack([x.action_mask for x in records]), device=self.device
        )
        actions = torch.as_tensor(
            [x.action for x in records], dtype=torch.long, device=self.device
        )
        old_log_probs = torch.as_tensor(
            [x.old_log_prob for x in records], dtype=torch.float32, device=self.device
        )
        advantages = torch.as_tensor(
            [x.advantage for x in records], dtype=torch.float32, device=self.device
        )
        returns = torch.as_tensor(
            [x.return_value for x in records], dtype=torch.float32, device=self.device
        )

        if len(records) > 1:
            advantages = (advantages - advantages.mean()) / (
                advantages.std(unbiased=False) + 1e-8
            )

        self.model.policy.set_training_mode(True)
        indices = list(range(len(records)))
        metrics: list[dict[str, float]] = []

        for _ in range(self.cfg.update_epochs):
            random.shuffle(indices)
            epoch_kls = []
            for start in range(0, len(indices), self.cfg.minibatch_size):
                mb = torch.as_tensor(
                    indices[start : start + self.cfg.minibatch_size],
                    dtype=torch.long,
                    device=self.device,
                )
                result = self._train_minibatch(
                    obs[mb],
                    masks[mb],
                    actions[mb],
                    old_log_probs[mb],
                    advantages[mb],
                    returns[mb],
                )
                metrics.append(result)
                epoch_kls.append(result["approx_kl"])

            if epoch_kls and float(np.mean(epoch_kls)) > self.cfg.target_kl:
                break

        self.model.policy.set_training_mode(False)
        if not metrics:
            raise RuntimeError("PPO update produced no minibatches")
        return {
            key: float(np.mean([item[key] for item in metrics]))
            for key in metrics[0]
        }

    def finalize_rollout(self, request) -> tuple[int, int, int, dict[str, float]]:
        with self.lock:
            if self.update_in_progress:
                raise RuntimeError("another update is already in progress")
            if request.expected_policy_version != self.policy_version:
                raise ValueError(
                    f"finalize expected policy={request.expected_policy_version}, "
                    f"actual={self.policy_version}"
                )
            if request.expected_transition_count != len(self.buffer):
                raise ValueError(
                    f"finalize expected {request.expected_transition_count} transitions, "
                    f"buffer has {len(self.buffer)}"
                )
            if not self.buffer:
                raise ValueError("cannot update an empty rollout")
            episodes = {x.episode_id for x in self.buffer}
            if episodes != {request.episode_id}:
                raise ValueError(
                    f"rollout episode mismatch: request={request.episode_id}, "
                    f"buffer={sorted(episodes)}"
                )
            versions = {x.policy_version for x in self.buffer}
            if versions != {self.policy_version}:
                raise ValueError(f"mixed policy versions in buffer: {sorted(versions)}")

            self.update_in_progress = True
            old_version = self.policy_version
            count = len(self.buffer)
            try:
                records = list(self.buffer)
                metrics = self._ppo_update(records)
                self.policy_version += 1
                self.update_count += 1
                checkpoint = self.output_dir / f"ppo_policy_v{self.policy_version}.zip"
                self.model.save(checkpoint)
                try:
                    self._record_training_metrics(
                        episode_id=request.episode_id,
                        old_version=old_version,
                        new_version=self.policy_version,
                        records=records,
                        metrics=metrics,
                    )
                except Exception as exc:
                    print(f"[METRICS_WARNING] failed to record training metrics: {exc}")
                self.buffer.clear()
                return old_version, self.policy_version, count, metrics
            finally:
                self.update_in_progress = False


class DispatchServicer(dispatch_pb2_grpc.DispatchServiceServicer):
    def __init__(self, core: PPOTrainingCore) -> None:
        self.core = core

    def GetNextDestination(self, request, context):
        try:
            response = self.core.decide(request)
            print(
                "[DECISION] "
                f"episode={request.episode_id} decision={request.decision_id} "
                f"truck={request.truck_id} seq={request.truck_sequence} "
                f"action={response.target_load_site_id} "
                f"policy={response.policy_version}"
            )
            return response
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except RuntimeError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"decision failed: {exc}")

    def SubmitTransition(self, request, context):
        try:
            count = self.core.submit_transition(request)
            print(
                "[TRANSITION_ACCEPTED] "
                f"episode={request.episode_id} decision={request.decision_id} "
                f"truck={request.truck_id} seq={request.truck_sequence} "
                f"policy={request.policy_version} buffered={count}"
            )
            return dispatch_pb2.TransitionAck(
                accepted=True,
                error_code="OK",
                message="accepted",
                received_count=count,
                policy_version=self.core.policy_version,
            )
        except ValueError as exc:
            return dispatch_pb2.TransitionAck(
                accepted=False,
                error_code="INVALID_TRANSITION",
                message=str(exc),
                received_count=len(self.core.buffer),
                policy_version=self.core.policy_version,
            )
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"submit failed: {exc}")

    def FinalizeRollout(self, request, context):
        try:
            old_v, new_v, count, metrics = self.core.finalize_rollout(request)
            print(
                "[POLICY_UPDATED] "
                f"episode={request.episode_id} old={old_v} new={new_v} "
                f"transitions={count} kl={metrics['approx_kl']:.6f}"
            )
            return dispatch_pb2.FinalizeRolloutResponse(
                updated=True,
                old_policy_version=old_v,
                new_policy_version=new_v,
                consumed_transition_count=count,
                error_code="OK",
                message="policy updated",
                policy_loss=metrics["policy_loss"],
                value_loss=metrics["value_loss"],
                entropy=metrics["entropy"],
                approx_kl=metrics["approx_kl"],
                clip_fraction=metrics["clip_fraction"],
            )
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except RuntimeError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"update failed: {exc}")

    def GetTrainingStatus(self, request, context):
        with self.core.lock:
            episode_id = self.core.buffer[0].episode_id if self.core.buffer else ""
            return dispatch_pb2.TrainingStatusResponse(
                policy_version=self.core.policy_version,
                buffered_transition_count=len(self.core.buffer),
                update_in_progress=self.core.update_in_progress,
                update_count=self.core.update_count,
                episode_id=episode_id,
            )


def build_server(servicer: DispatchServicer, port: int, workers: int):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=workers))
    dispatch_pb2_grpc.add_DispatchServiceServicer_to_server(servicer, server)
    if server.add_insecure_port(f"[::]:{port}") == 0:
        raise RuntimeError(f"failed to bind port {port}")
    return server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model-path",
        default=None,
        help="Optional checkpoint path. Omit to train a fresh policy.",
    )
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--decision-port", type=int, default=50051)
    parser.add_argument("--transition-port", type=int, default=50052)
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--policy-version", type=int, default=0)
    parser.add_argument(
        "--output-dir",
        default="training_output",
        help="Directory for checkpoints, logs, metrics, and training curves.",
    )
    parser.add_argument(
        "--transition-log",
        default=None,
        help="Defaults to <output-dir>/transitions.jsonl.",
    )
    parser.add_argument(
        "--metrics-log",
        default=None,
        help="Defaults to <output-dir>/training_metrics.csv.",
    )
    parser.add_argument(
        "--curve-file",
        default=None,
        help="Defaults to <output-dir>/training_curves.png.",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Record CSV metrics without generating the PNG training curve.",
    )
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--gamma-per-minute", type=float, default=0.995)
    parser.add_argument("--gae-lambda-per-minute", type=float, default=0.97)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--clip-range", type=float, default=0.2)
    parser.add_argument("--entropy-coef", type=float, default=0.01)
    parser.add_argument("--value-coef", type=float, default=0.5)
    parser.add_argument("--max-grad-norm", type=float, default=0.5)
    parser.add_argument("--update-epochs", type=int, default=10)
    parser.add_argument("--minibatch-size", type=int, default=64)
    parser.add_argument("--target-kl", type=float, default=0.03)
    args = parser.parse_args()

    if args.transition_log is None:
        args.transition_log = str(Path(args.output_dir) / "transitions.jsonl")
    if args.metrics_log is None:
        args.metrics_log = str(Path(args.output_dir) / "training_metrics.csv")
    if args.curve_file is None:
        args.curve_file = str(Path(args.output_dir) / "training_curves.png")

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    cfg = TrainConfig(
        gamma_per_minute=args.gamma_per_minute,
        gae_lambda_per_minute=args.gae_lambda_per_minute,
        learning_rate=args.learning_rate,
        clip_range=args.clip_range,
        entropy_coef=args.entropy_coef,
        value_coef=args.value_coef,
        max_grad_norm=args.max_grad_norm,
        update_epochs=args.update_epochs,
        minibatch_size=args.minibatch_size,
        target_kl=args.target_kl,
    )
    if args.model_path:
        print(f"[MODEL_INIT] mode=checkpoint path={args.model_path}")
    else:
        print(f"[MODEL_INIT] mode=fresh seed={args.seed}")

    model = load_or_create_model(
        args.model_path,
        args.device,
        cfg,
        args.seed,
    )
    core = PPOTrainingCore(
        model=model,
        cfg=cfg,
        output_dir=Path(args.output_dir),
        transition_log=Path(args.transition_log),
        metrics_log=Path(args.metrics_log),
        curve_file=None if args.no_plot else Path(args.curve_file),
        policy_version=args.policy_version,
    )
    servicer = DispatchServicer(core)
    decision_server = build_server(servicer, args.decision_port, args.workers)
    transition_server = build_server(servicer, args.transition_port, args.workers)
    decision_server.start()
    transition_server.start()
    print(
        f"[READY] decision={args.decision_port} transition={args.transition_port} "
        f"policy={args.policy_version} device={args.device} "
        f"output={args.output_dir} metrics={args.metrics_log} "
        f"curve={'disabled' if args.no_plot else args.curve_file}"
    )

    try:
        decision_server.wait_for_termination()
    except KeyboardInterrupt:
        decision_server.stop(grace=5)
        transition_server.stop(grace=5)


if __name__ == "__main__":
    main()
