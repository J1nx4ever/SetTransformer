#!/usr/bin/env bash
set -euo pipefail
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. dispatch.proto
echo "Python gRPC files generated."

