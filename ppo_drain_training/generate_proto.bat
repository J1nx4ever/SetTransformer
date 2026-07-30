@echo off
setlocal
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. dispatch.proto
if errorlevel 1 exit /b 1
echo Python gRPC files generated.

