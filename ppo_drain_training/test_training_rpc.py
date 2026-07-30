from __future__ import annotations

import argparse

import grpc

import dispatch_pb2
import dispatch_pb2_grpc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="localhost:50052")
    parser.add_argument("--finalize", action="store_true")
    parser.add_argument("--episode-id", default="")
    parser.add_argument("--policy-version", type=int, default=0)
    parser.add_argument("--transition-count", type=int, default=0)
    parser.add_argument("--episode-finished", action="store_true")
    args = parser.parse_args()

    with grpc.insecure_channel(args.host) as channel:
        stub = dispatch_pb2_grpc.DispatchServiceStub(channel)
        if not args.finalize:
            status = stub.GetTrainingStatus(dispatch_pb2.TrainingStatusRequest())
            print(
                "policy_version=", status.policy_version,
                " buffered=", status.buffered_transition_count,
                " updating=", status.update_in_progress,
                " updates=", status.update_count,
                " episode=", status.episode_id,
                sep="",
            )
            return

        response = stub.FinalizeRollout(
            dispatch_pb2.FinalizeRolloutRequest(
                episode_id=args.episode_id,
                expected_policy_version=args.policy_version,
                expected_transition_count=args.transition_count,
                episode_finished=args.episode_finished,
            )
        )
        print(response)


if __name__ == "__main__":
    main()

