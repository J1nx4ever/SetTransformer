# AnyLogic Drain PPO Training Service

This project replaces the inference-only Python script with a masked PPO
training service compatible with the current 29-dimensional AnyLogic
observation and four load-site actions.

## Services

- `localhost:50051`: `GetNextDestination`
- `localhost:50052`: `SubmitTransition`, `FinalizeRollout`, `GetTrainingStatus`

Both ports share one model, one optimizer, one transition buffer, one lock, and
one `policy_version`.

## 1. Install and generate Python gRPC files

Windows:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
generate_proto.bat
```

Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
chmod +x generate_proto.sh
./generate_proto.sh
```

## 2. Start from an existing SB3 model

```bat
python train_server.py --model-path ppo_mine_dispatch_v13.zip --device cuda --policy-version 0
```

For a fresh MLP policy, omit `--model-path`:

```bat
python train_server.py --device cuda --policy-version 0
```

The server writes transitions to `training_output/transitions.jsonl`, appends
one summary row per PPO update to `training_output/training_metrics.csv`,
refreshes `training_output/training_curves.png`, and saves each successful
update as `training_output/ppo_policy_vN.zip`.

Use a custom output directory for one training run:

```bat
python train_server.py --device cuda --output-dir runs/experiment_01
```

All default output files will be placed under that directory. Individual paths
can also be overridden with `--transition-log`, `--metrics-log`, and
`--curve-file`. Use `--no-plot` to keep recording CSV metrics without creating
the PNG curve.

The curve is updated after every successful `FinalizeRollout` call. It contains
rollout reward sum/mean, policy and value losses, entropy, approximate KL, and
clip fraction. Open `training_curves.png` while training to inspect the latest
result.

## 3. Check service status

```bat
python test_training_rpc.py
```

Example before update:

```text
policy_version=0 buffered=256 updating=False updates=0 episode=EP_xxx
```

## 4. Finalize only after AnyLogic drain completes

When AnyLogic logs `POLICY_UPDATE_READY`, call:

```bat
python test_training_rpc.py --finalize --episode-id EP_xxx --policy-version 0 --transition-count 256
```

On success, Python returns `old_policy_version=0`, `new_policy_version=1`, and
training metrics. AnyLogic must then call:

```java
resumeAfterPolicyUpdate(1L);
```

Do not increment the AnyLogic version before `FinalizeRollout` succeeds.

## PPO semantics

- Action masks are applied during both sampling and PPO loss evaluation.
- Transitions are grouped by `(episode_id, truck_id)` and ordered by
  `truck_sequence` for GAE.
- Discounting uses elapsed simulation time:
  `gamma_dt = gamma_per_minute ** delta_time_min`.
- A true terminal state does not bootstrap value.
- A time-limit truncation bootstraps `next_value`, but stops GAE recursion.
- The final transition of a policy rollout also bootstraps `next_value` and
  stops recursion across the policy update boundary.
- The server rejects duplicate decisions, mixed policy versions, invalid
  actions, incorrect transition counts, and episode mismatches.

## Java generation

The updated proto adds `FinalizeRollout` and `GetTrainingStatus`. Regenerate the
Java protobuf/gRPC classes and rebuild the JAR used by AnyLogic before adding
automatic update calls to Main. The existing request, response, observation,
and transition field numbers remain unchanged.
