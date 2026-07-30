from __future__ import annotations

import argparse
import json
import math
import threading
from concurrent import futures
from pathlib import Path

import grpc
from google.protobuf.json_format import MessageToDict
import sys

# 添加的是文件夹路径，不是文件路径
sys.path.append(r'/home/jinx/桌面/SetTransformer/build/generated/python')

# 现在可以直接导入模块名（不带 .py 后缀）
import dispatch_pb2
import dispatch_pb2_grpc

class TransitionReceiver(dispatch_pb2_grpc.DispatchServiceServicer):
    """Phase 1 server: validates and persists transitions; it never trains."""

    def __init__(self, output_path: Path) -> None:
        self.output_path = output_path
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.received_count = 0
        self.seen_decisions: set[tuple[str, int]] = set()
        self.last_sequence: dict[tuple[str, int], int] = {}

    def GetNextDestination(self, request, context):
        context.abort(
            grpc.StatusCode.UNIMPLEMENTED,
            "Phase-1 receiver only implements SubmitTransition. "
            "Keep using the existing PPO decision server for decisions.",
        )

    def SubmitTransition(self, request, context):
        error = self._validate(request)
        if error:
            return dispatch_pb2.TransitionAck(
                accepted=False,
                error_code=error[0],
                message=error[1],
                received_count=self.received_count,
                policy_version=request.policy_version,
            )

        key = (request.episode_id, request.decision_id)
        truck_key = (request.episode_id, request.truck_id)

        record = MessageToDict(
            request,
            preserving_proto_field_name=True,
            always_print_fields_with_no_presence=True,
        )

        with self.lock:
            if key in self.seen_decisions:
                return dispatch_pb2.TransitionAck(
                    accepted=False,
                    error_code="DUPLICATE_DECISION",
                    message=f"duplicate decision_id={request.decision_id}",
                    received_count=self.received_count,
                    policy_version=request.policy_version,
                )

            previous = self.last_sequence.get(truck_key)
            if previous is not None and request.truck_sequence != previous + 1:
                return dispatch_pb2.TransitionAck(
                    accepted=False,
                    error_code="SEQUENCE_GAP",
                    message=(
                        f"truck={request.truck_id}: expected sequence "
                        f"{previous + 1}, got {request.truck_sequence}"
                    ),
                    received_count=self.received_count,
                    policy_version=request.policy_version,
                )

            with self.output_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")

            self.seen_decisions.add(key)
            self.last_sequence[truck_key] = request.truck_sequence
            self.received_count += 1

        print(
            "[TRANSITION_OK] "
            f"episode={request.episode_id} truck={request.truck_id} "
            f"seq={request.truck_sequence} decision={request.decision_id} "
            f"reward={request.reward:.6f} dt={request.delta_time_min:.3f}"
        )

        return dispatch_pb2.TransitionAck(
            accepted=True,
            error_code="OK",
            message="transition persisted",
            received_count=self.received_count,
            policy_version=request.policy_version,
        )

    @staticmethod
    def _validate(request):
        if not request.episode_id:
            return "EMPTY_EPISODE", "episode_id is required"
        if request.decision_id <= 0:
            return "INVALID_DECISION", "decision_id must be positive"
        if request.truck_sequence <= 0:
            return "INVALID_SEQUENCE", "truck_sequence must be positive"
        if request.delta_time_min <= 0 or not math.isfinite(request.delta_time_min):
            return "INVALID_DELTA_TIME", "delta_time_min must be finite and positive"
        if not math.isfinite(request.reward):
            return "INVALID_REWARD", "reward must be finite"
        if not request.HasField("obs") or not request.HasField("next_obs"):
            return "MISSING_OBSERVATION", "obs and next_obs are required"
        if request.action < 0 or request.action >= len(request.action_mask.valid_actions):
            return "INVALID_ACTION", "action is outside action_mask"
        if not request.action_mask.valid_actions[request.action]:
            return "MASKED_ACTION", "executed action is invalid in action_mask"
        return None


def serve(port: int, output_path: Path) -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    dispatch_pb2_grpc.add_DispatchServiceServicer_to_server(
        TransitionReceiver(output_path), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"Phase-1 transition receiver listening on port {port}")
    print(f"Writing JSONL to {output_path.resolve()}")
    server.wait_for_termination()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=50052)
    parser.add_argument(
        "--output", type=Path, default=Path("logs/transitions.jsonl")
    )
    args = parser.parse_args()
    serve(args.port, args.output)
