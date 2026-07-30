from __future__ import annotations

import argparse
import math
import threading
from concurrent import futures
from pathlib import Path

import grpc
import gymnasium as gym
import numpy as np
import torch
from gymnasium import spaces
from stable_baselines3 import PPO

import dispatch_pb2
import dispatch_pb2_grpc


# 只需修改这里即可选择模型。命令行 --model-path 会覆盖此值。
MODEL_PATH = r"training_output_reward_v1/ppo_policy_v4.zip"
DEVICE = "cpu"

OBS_DIM = 29
ACTION_COUNT = 4

MAX_TRAVEL_TIME = 600.0
MAX_QUEUE_SIZE = 20.0
MAX_INCOMING = 20.0
MAX_WAIT_TIME = 3000.0
MAX_EMPTY_SPOT = 10.0
MAX_LOCATION_ID = 3.0
GRADE_GAP_SCALE = 0.05


class PolicyOnlyEnv(gym.Env):
    """Only supplies the observation/action spaces required by PPO.load()."""

    metadata = {}

    def __init__(self) -> None:
        self.observation_space = spaces.Box(
            low=-np.inf,
            high=np.inf,
            shape=(OBS_DIM,),
            dtype=np.float32,
        )
        self.action_space = spaces.Discrete(ACTION_COUNT)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        return np.zeros(OBS_DIM, dtype=np.float32), {}

    def step(self, action):
        raise RuntimeError("PolicyOnlyEnv is never stepped")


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


def load_model(model_path: str, device: str) -> PPO:
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"model not found: {path.resolve()}")

    model = PPO.load(path, env=PolicyOnlyEnv(), device=device)
    if model.observation_space.shape != (OBS_DIM,):
        raise ValueError(f"model observation shape must be ({OBS_DIM},)")
    if getattr(model.action_space, "n", None) != ACTION_COUNT:
        raise ValueError(f"model action count must be {ACTION_COUNT}")
    model.policy.set_training_mode(False)
    return model


class InferenceCore:
    """Fixed PPO model plus a fake training protocol for unchanged AnyLogic."""

    def __init__(self, model: PPO, initial_policy_version: int) -> None:
        self.model = model
        self.communication_policy_version = initial_policy_version
        self.received_count = 0
        self.update_count = 0
        self.episode_id = ""
        self.seen_keys: set[tuple[str, int]] = set()
        self.lock = threading.RLock()

    @property
    def device(self) -> torch.device:
        return self.model.policy.device

    def _policy_outputs(
        self,
        obs: torch.Tensor,
        masks: torch.Tensor,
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
        masked_logits = logits.masked_fill(~masks, -1e9)
        distribution = torch.distributions.Categorical(logits=masked_logits)
        values = policy.value_net(latent_vf).flatten()
        return distribution, values

    def decide(self, request) -> dispatch_pb2.DispatchResponse:
        with self.lock, torch.no_grad():
            # AnyLogic版本只作为通信版本；不要求等于checkpoint文件名中的版本。
            self.communication_policy_version = int(request.expected_policy_version)

            obs = parse_observation(request.obs)
            mask = parse_mask(request.action_mask)
            obs_t = torch.as_tensor(obs, device=self.device).reshape(1, -1)
            mask_t = torch.as_tensor(mask, device=self.device).reshape(1, -1)
            distribution, values = self._policy_outputs(obs_t, mask_t)

            # 评估阶段固定采用确定性合法动作，不再进行随机采样。
            action_t = torch.argmax(distribution.logits, dim=-1)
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
                policy_version=int(request.expected_policy_version),
                episode_id=request.episode_id,
                decision_id=request.decision_id,
                truck_id=request.truck_id,
                truck_sequence=request.truck_sequence,
                mask_applied=not bool(mask.all()),
                error_code="OK",
            )

    def discard_transition(self, request) -> int:
        with self.lock:
            self.communication_policy_version = int(request.policy_version)
            self.episode_id = request.episode_id
            key = (request.episode_id, int(request.decision_id))
            if key not in self.seen_keys:
                self.seen_keys.add(key)
                self.received_count += 1
            return self.received_count

    def skip_update(self, request) -> tuple[int, int, int]:
        with self.lock:
            old_version = int(request.expected_policy_version)
            expected_count = int(request.expected_transition_count)
            new_version = old_version + 1

            # AnyLogic会严格检查返回的count和版本，因此按请求确认。
            self.communication_policy_version = new_version
            self.received_count = 0
            self.seen_keys.clear()
            self.episode_id = ""
            self.update_count += 1
            return old_version, new_version, expected_count


class InferenceServicer(dispatch_pb2_grpc.DispatchServiceServicer):
    def __init__(self, core: InferenceCore, model_path: str) -> None:
        self.core = core
        self.model_name = Path(model_path).name

    def GetNextDestination(self, request, context):
        try:
            response = self.core.decide(request)
            print(
                "[PREDICT] "
                f"episode={request.episode_id} decision={request.decision_id} "
                f"truck={request.truck_id} action={response.target_load_site_id} "
                f"communication_policy={response.policy_version} "
                f"loaded_model={self.model_name}"
            )
            return response
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"prediction failed: {exc}")

    def SubmitTransition(self, request, context):
        try:
            count = self.core.discard_transition(request)
            print(
                "[TRANSITION_DISCARDED] "
                f"episode={request.episode_id} decision={request.decision_id} "
                f"truck={request.truck_id} policy={request.policy_version} "
                f"received={count}"
            )
            return dispatch_pb2.TransitionAck(
                accepted=True,
                error_code="OK",
                message="accepted and discarded; inference only",
                received_count=count,
                policy_version=int(request.policy_version),
            )
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"discard failed: {exc}")

    def FinalizeRollout(self, request, context):
        try:
            old_v, new_v, count = self.core.skip_update(request)
            print(
                "[UPDATE_SKIPPED] "
                f"episode={request.episode_id} old={old_v} new={new_v} "
                f"consumed={count} loaded_model={self.model_name}"
            )
            return dispatch_pb2.FinalizeRolloutResponse(
                updated=True,
                old_policy_version=old_v,
                new_policy_version=new_v,
                consumed_transition_count=count,
                error_code="OK",
                message="update skipped; fixed model inference",
                policy_loss=0.0,
                value_loss=0.0,
                entropy=0.0,
                approx_kl=0.0,
                clip_fraction=0.0,
            )
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, f"skip update failed: {exc}")

    def GetTrainingStatus(self, request, context):
        with self.core.lock:
            return dispatch_pb2.TrainingStatusResponse(
                policy_version=self.core.communication_policy_version,
                buffered_transition_count=self.core.received_count,
                update_in_progress=False,
                update_count=self.core.update_count,
                episode_id=self.core.episode_id,
            )


def build_server(servicer: InferenceServicer, port: int, workers: int):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=workers))
    dispatch_pb2_grpc.add_DispatchServiceServicer_to_server(servicer, server)
    if server.add_insecure_port(f"[::]:{port}") == 0:
        raise RuntimeError(f"failed to bind port {port}")
    return server


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fixed-model inference server compatible with unchanged AnyLogic"
    )
    parser.add_argument("--model-path", default=MODEL_PATH)
    parser.add_argument("--device", default=DEVICE)
    parser.add_argument("--decision-port", type=int, default=50051)
    parser.add_argument("--transition-port", type=int, default=50052)
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument(
        "--initial-policy-version",
        type=int,
        default=0,
        help="AnyLogic communication version; normally keep 0",
    )
    args = parser.parse_args()

    model = load_model(args.model_path, args.device)
    core = InferenceCore(model, args.initial_policy_version)
    servicer = InferenceServicer(core, args.model_path)
    decision_server = build_server(servicer, args.decision_port, args.workers)
    transition_server = build_server(servicer, args.transition_port, args.workers)
    decision_server.start()
    transition_server.start()

    print(
        f"[MODEL_LOADED] path={Path(args.model_path).resolve()} "
        f"device={model.policy.device}"
    )
    print(
        f"[READY] decision={args.decision_port} "
        f"transition={args.transition_port} "
        f"communication_policy={args.initial_policy_version}"
    )
    print("[MODE] inference_only=true training=false checkpoint_writes=false")

    try:
        decision_server.wait_for_termination()
    except KeyboardInterrupt:
        decision_server.stop(grace=5)
        transition_server.stop(grace=5)


if __name__ == "__main__":
    main()