package DRL.grpc;

import static io.grpc.MethodDescriptor.generateFullMethodName;

/**
 */
@javax.annotation.Generated(
    value = "by gRPC proto compiler (version 1.68.0)",
    comments = "Source: dispatch.proto")
@io.grpc.stub.annotations.GrpcGenerated
public final class DispatchServiceGrpc {

  private DispatchServiceGrpc() {}

  public static final java.lang.String SERVICE_NAME = "DRL.DispatchService";

  // Static method descriptors that strictly reflect the proto.
  private static volatile io.grpc.MethodDescriptor<DRL.grpc.DispatchRequest,
      DRL.grpc.DispatchResponse> getGetNextDestinationMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "GetNextDestination",
      requestType = DRL.grpc.DispatchRequest.class,
      responseType = DRL.grpc.DispatchResponse.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<DRL.grpc.DispatchRequest,
      DRL.grpc.DispatchResponse> getGetNextDestinationMethod() {
    io.grpc.MethodDescriptor<DRL.grpc.DispatchRequest, DRL.grpc.DispatchResponse> getGetNextDestinationMethod;
    if ((getGetNextDestinationMethod = DispatchServiceGrpc.getGetNextDestinationMethod) == null) {
      synchronized (DispatchServiceGrpc.class) {
        if ((getGetNextDestinationMethod = DispatchServiceGrpc.getGetNextDestinationMethod) == null) {
          DispatchServiceGrpc.getGetNextDestinationMethod = getGetNextDestinationMethod =
              io.grpc.MethodDescriptor.<DRL.grpc.DispatchRequest, DRL.grpc.DispatchResponse>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "GetNextDestination"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.DispatchRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.DispatchResponse.getDefaultInstance()))
              .setSchemaDescriptor(new DispatchServiceMethodDescriptorSupplier("GetNextDestination"))
              .build();
        }
      }
    }
    return getGetNextDestinationMethod;
  }

  private static volatile io.grpc.MethodDescriptor<DRL.grpc.DispatchTransition,
      DRL.grpc.TransitionAck> getSubmitTransitionMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "SubmitTransition",
      requestType = DRL.grpc.DispatchTransition.class,
      responseType = DRL.grpc.TransitionAck.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<DRL.grpc.DispatchTransition,
      DRL.grpc.TransitionAck> getSubmitTransitionMethod() {
    io.grpc.MethodDescriptor<DRL.grpc.DispatchTransition, DRL.grpc.TransitionAck> getSubmitTransitionMethod;
    if ((getSubmitTransitionMethod = DispatchServiceGrpc.getSubmitTransitionMethod) == null) {
      synchronized (DispatchServiceGrpc.class) {
        if ((getSubmitTransitionMethod = DispatchServiceGrpc.getSubmitTransitionMethod) == null) {
          DispatchServiceGrpc.getSubmitTransitionMethod = getSubmitTransitionMethod =
              io.grpc.MethodDescriptor.<DRL.grpc.DispatchTransition, DRL.grpc.TransitionAck>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "SubmitTransition"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.DispatchTransition.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.TransitionAck.getDefaultInstance()))
              .setSchemaDescriptor(new DispatchServiceMethodDescriptorSupplier("SubmitTransition"))
              .build();
        }
      }
    }
    return getSubmitTransitionMethod;
  }

  private static volatile io.grpc.MethodDescriptor<DRL.grpc.FinalizeRolloutRequest,
      DRL.grpc.FinalizeRolloutResponse> getFinalizeRolloutMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "FinalizeRollout",
      requestType = DRL.grpc.FinalizeRolloutRequest.class,
      responseType = DRL.grpc.FinalizeRolloutResponse.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<DRL.grpc.FinalizeRolloutRequest,
      DRL.grpc.FinalizeRolloutResponse> getFinalizeRolloutMethod() {
    io.grpc.MethodDescriptor<DRL.grpc.FinalizeRolloutRequest, DRL.grpc.FinalizeRolloutResponse> getFinalizeRolloutMethod;
    if ((getFinalizeRolloutMethod = DispatchServiceGrpc.getFinalizeRolloutMethod) == null) {
      synchronized (DispatchServiceGrpc.class) {
        if ((getFinalizeRolloutMethod = DispatchServiceGrpc.getFinalizeRolloutMethod) == null) {
          DispatchServiceGrpc.getFinalizeRolloutMethod = getFinalizeRolloutMethod =
              io.grpc.MethodDescriptor.<DRL.grpc.FinalizeRolloutRequest, DRL.grpc.FinalizeRolloutResponse>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "FinalizeRollout"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.FinalizeRolloutRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.FinalizeRolloutResponse.getDefaultInstance()))
              .setSchemaDescriptor(new DispatchServiceMethodDescriptorSupplier("FinalizeRollout"))
              .build();
        }
      }
    }
    return getFinalizeRolloutMethod;
  }

  private static volatile io.grpc.MethodDescriptor<DRL.grpc.TrainingStatusRequest,
      DRL.grpc.TrainingStatusResponse> getGetTrainingStatusMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "GetTrainingStatus",
      requestType = DRL.grpc.TrainingStatusRequest.class,
      responseType = DRL.grpc.TrainingStatusResponse.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<DRL.grpc.TrainingStatusRequest,
      DRL.grpc.TrainingStatusResponse> getGetTrainingStatusMethod() {
    io.grpc.MethodDescriptor<DRL.grpc.TrainingStatusRequest, DRL.grpc.TrainingStatusResponse> getGetTrainingStatusMethod;
    if ((getGetTrainingStatusMethod = DispatchServiceGrpc.getGetTrainingStatusMethod) == null) {
      synchronized (DispatchServiceGrpc.class) {
        if ((getGetTrainingStatusMethod = DispatchServiceGrpc.getGetTrainingStatusMethod) == null) {
          DispatchServiceGrpc.getGetTrainingStatusMethod = getGetTrainingStatusMethod =
              io.grpc.MethodDescriptor.<DRL.grpc.TrainingStatusRequest, DRL.grpc.TrainingStatusResponse>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "GetTrainingStatus"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.TrainingStatusRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.TrainingStatusResponse.getDefaultInstance()))
              .setSchemaDescriptor(new DispatchServiceMethodDescriptorSupplier("GetTrainingStatus"))
              .build();
        }
      }
    }
    return getGetTrainingStatusMethod;
  }

  private static volatile io.grpc.MethodDescriptor<DRL.grpc.TrainingStateRequest,
      DRL.grpc.TrainingStateResponse> getGetTrainingStateMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "GetTrainingState",
      requestType = DRL.grpc.TrainingStateRequest.class,
      responseType = DRL.grpc.TrainingStateResponse.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<DRL.grpc.TrainingStateRequest,
      DRL.grpc.TrainingStateResponse> getGetTrainingStateMethod() {
    io.grpc.MethodDescriptor<DRL.grpc.TrainingStateRequest, DRL.grpc.TrainingStateResponse> getGetTrainingStateMethod;
    if ((getGetTrainingStateMethod = DispatchServiceGrpc.getGetTrainingStateMethod) == null) {
      synchronized (DispatchServiceGrpc.class) {
        if ((getGetTrainingStateMethod = DispatchServiceGrpc.getGetTrainingStateMethod) == null) {
          DispatchServiceGrpc.getGetTrainingStateMethod = getGetTrainingStateMethod =
              io.grpc.MethodDescriptor.<DRL.grpc.TrainingStateRequest, DRL.grpc.TrainingStateResponse>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "GetTrainingState"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.TrainingStateRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  DRL.grpc.TrainingStateResponse.getDefaultInstance()))
              .setSchemaDescriptor(new DispatchServiceMethodDescriptorSupplier("GetTrainingState"))
              .build();
        }
      }
    }
    return getGetTrainingStateMethod;
  }

  /**
   * Creates a new async stub that supports all call types for the service
   */
  public static DispatchServiceStub newStub(io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<DispatchServiceStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<DispatchServiceStub>() {
        @java.lang.Override
        public DispatchServiceStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new DispatchServiceStub(channel, callOptions);
        }
      };
    return DispatchServiceStub.newStub(factory, channel);
  }

  /**
   * Creates a new blocking-style stub that supports unary and streaming output calls on the service
   */
  public static DispatchServiceBlockingStub newBlockingStub(
      io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<DispatchServiceBlockingStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<DispatchServiceBlockingStub>() {
        @java.lang.Override
        public DispatchServiceBlockingStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new DispatchServiceBlockingStub(channel, callOptions);
        }
      };
    return DispatchServiceBlockingStub.newStub(factory, channel);
  }

  /**
   * Creates a new ListenableFuture-style stub that supports unary calls on the service
   */
  public static DispatchServiceFutureStub newFutureStub(
      io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<DispatchServiceFutureStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<DispatchServiceFutureStub>() {
        @java.lang.Override
        public DispatchServiceFutureStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new DispatchServiceFutureStub(channel, callOptions);
        }
      };
    return DispatchServiceFutureStub.newStub(factory, channel);
  }

  /**
   */
  public interface AsyncService {

    /**
     */
    default void getNextDestination(DRL.grpc.DispatchRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.DispatchResponse> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getGetNextDestinationMethod(), responseObserver);
    }

    /**
     */
    default void submitTransition(DRL.grpc.DispatchTransition request,
        io.grpc.stub.StreamObserver<DRL.grpc.TransitionAck> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getSubmitTransitionMethod(), responseObserver);
    }

    /**
     */
    default void finalizeRollout(DRL.grpc.FinalizeRolloutRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.FinalizeRolloutResponse> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getFinalizeRolloutMethod(), responseObserver);
    }

    /**
     */
    default void getTrainingStatus(DRL.grpc.TrainingStatusRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.TrainingStatusResponse> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getGetTrainingStatusMethod(), responseObserver);
    }

    /**
     */
    default void getTrainingState(DRL.grpc.TrainingStateRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.TrainingStateResponse> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getGetTrainingStateMethod(), responseObserver);
    }
  }

  /**
   * Base class for the server implementation of the service DispatchService.
   */
  public static abstract class DispatchServiceImplBase
      implements io.grpc.BindableService, AsyncService {

    @java.lang.Override public final io.grpc.ServerServiceDefinition bindService() {
      return DispatchServiceGrpc.bindService(this);
    }
  }

  /**
   * A stub to allow clients to do asynchronous rpc calls to service DispatchService.
   */
  public static final class DispatchServiceStub
      extends io.grpc.stub.AbstractAsyncStub<DispatchServiceStub> {
    private DispatchServiceStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected DispatchServiceStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new DispatchServiceStub(channel, callOptions);
    }

    /**
     */
    public void getNextDestination(DRL.grpc.DispatchRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.DispatchResponse> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getGetNextDestinationMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public void submitTransition(DRL.grpc.DispatchTransition request,
        io.grpc.stub.StreamObserver<DRL.grpc.TransitionAck> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getSubmitTransitionMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public void finalizeRollout(DRL.grpc.FinalizeRolloutRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.FinalizeRolloutResponse> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getFinalizeRolloutMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public void getTrainingStatus(DRL.grpc.TrainingStatusRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.TrainingStatusResponse> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getGetTrainingStatusMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public void getTrainingState(DRL.grpc.TrainingStateRequest request,
        io.grpc.stub.StreamObserver<DRL.grpc.TrainingStateResponse> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getGetTrainingStateMethod(), getCallOptions()), request, responseObserver);
    }
  }

  /**
   * A stub to allow clients to do synchronous rpc calls to service DispatchService.
   */
  public static final class DispatchServiceBlockingStub
      extends io.grpc.stub.AbstractBlockingStub<DispatchServiceBlockingStub> {
    private DispatchServiceBlockingStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected DispatchServiceBlockingStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new DispatchServiceBlockingStub(channel, callOptions);
    }

    /**
     */
    public DRL.grpc.DispatchResponse getNextDestination(DRL.grpc.DispatchRequest request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getGetNextDestinationMethod(), getCallOptions(), request);
    }

    /**
     */
    public DRL.grpc.TransitionAck submitTransition(DRL.grpc.DispatchTransition request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getSubmitTransitionMethod(), getCallOptions(), request);
    }

    /**
     */
    public DRL.grpc.FinalizeRolloutResponse finalizeRollout(DRL.grpc.FinalizeRolloutRequest request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getFinalizeRolloutMethod(), getCallOptions(), request);
    }

    /**
     */
    public DRL.grpc.TrainingStatusResponse getTrainingStatus(DRL.grpc.TrainingStatusRequest request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getGetTrainingStatusMethod(), getCallOptions(), request);
    }

    /**
     */
    public DRL.grpc.TrainingStateResponse getTrainingState(DRL.grpc.TrainingStateRequest request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getGetTrainingStateMethod(), getCallOptions(), request);
    }
  }

  /**
   * A stub to allow clients to do ListenableFuture-style rpc calls to service DispatchService.
   */
  public static final class DispatchServiceFutureStub
      extends io.grpc.stub.AbstractFutureStub<DispatchServiceFutureStub> {
    private DispatchServiceFutureStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected DispatchServiceFutureStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new DispatchServiceFutureStub(channel, callOptions);
    }

    /**
     */
    public com.google.common.util.concurrent.ListenableFuture<DRL.grpc.DispatchResponse> getNextDestination(
        DRL.grpc.DispatchRequest request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getGetNextDestinationMethod(), getCallOptions()), request);
    }

    /**
     */
    public com.google.common.util.concurrent.ListenableFuture<DRL.grpc.TransitionAck> submitTransition(
        DRL.grpc.DispatchTransition request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getSubmitTransitionMethod(), getCallOptions()), request);
    }

    /**
     */
    public com.google.common.util.concurrent.ListenableFuture<DRL.grpc.FinalizeRolloutResponse> finalizeRollout(
        DRL.grpc.FinalizeRolloutRequest request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getFinalizeRolloutMethod(), getCallOptions()), request);
    }

    /**
     */
    public com.google.common.util.concurrent.ListenableFuture<DRL.grpc.TrainingStatusResponse> getTrainingStatus(
        DRL.grpc.TrainingStatusRequest request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getGetTrainingStatusMethod(), getCallOptions()), request);
    }

    /**
     */
    public com.google.common.util.concurrent.ListenableFuture<DRL.grpc.TrainingStateResponse> getTrainingState(
        DRL.grpc.TrainingStateRequest request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getGetTrainingStateMethod(), getCallOptions()), request);
    }
  }

  private static final int METHODID_GET_NEXT_DESTINATION = 0;
  private static final int METHODID_SUBMIT_TRANSITION = 1;
  private static final int METHODID_FINALIZE_ROLLOUT = 2;
  private static final int METHODID_GET_TRAINING_STATUS = 3;
  private static final int METHODID_GET_TRAINING_STATE = 4;

  private static final class MethodHandlers<Req, Resp> implements
      io.grpc.stub.ServerCalls.UnaryMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.ServerStreamingMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.ClientStreamingMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.BidiStreamingMethod<Req, Resp> {
    private final AsyncService serviceImpl;
    private final int methodId;

    MethodHandlers(AsyncService serviceImpl, int methodId) {
      this.serviceImpl = serviceImpl;
      this.methodId = methodId;
    }

    @java.lang.Override
    @java.lang.SuppressWarnings("unchecked")
    public void invoke(Req request, io.grpc.stub.StreamObserver<Resp> responseObserver) {
      switch (methodId) {
        case METHODID_GET_NEXT_DESTINATION:
          serviceImpl.getNextDestination((DRL.grpc.DispatchRequest) request,
              (io.grpc.stub.StreamObserver<DRL.grpc.DispatchResponse>) responseObserver);
          break;
        case METHODID_SUBMIT_TRANSITION:
          serviceImpl.submitTransition((DRL.grpc.DispatchTransition) request,
              (io.grpc.stub.StreamObserver<DRL.grpc.TransitionAck>) responseObserver);
          break;
        case METHODID_FINALIZE_ROLLOUT:
          serviceImpl.finalizeRollout((DRL.grpc.FinalizeRolloutRequest) request,
              (io.grpc.stub.StreamObserver<DRL.grpc.FinalizeRolloutResponse>) responseObserver);
          break;
        case METHODID_GET_TRAINING_STATUS:
          serviceImpl.getTrainingStatus((DRL.grpc.TrainingStatusRequest) request,
              (io.grpc.stub.StreamObserver<DRL.grpc.TrainingStatusResponse>) responseObserver);
          break;
        case METHODID_GET_TRAINING_STATE:
          serviceImpl.getTrainingState((DRL.grpc.TrainingStateRequest) request,
              (io.grpc.stub.StreamObserver<DRL.grpc.TrainingStateResponse>) responseObserver);
          break;
        default:
          throw new AssertionError();
      }
    }

    @java.lang.Override
    @java.lang.SuppressWarnings("unchecked")
    public io.grpc.stub.StreamObserver<Req> invoke(
        io.grpc.stub.StreamObserver<Resp> responseObserver) {
      switch (methodId) {
        default:
          throw new AssertionError();
      }
    }
  }

  public static final io.grpc.ServerServiceDefinition bindService(AsyncService service) {
    return io.grpc.ServerServiceDefinition.builder(getServiceDescriptor())
        .addMethod(
          getGetNextDestinationMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              DRL.grpc.DispatchRequest,
              DRL.grpc.DispatchResponse>(
                service, METHODID_GET_NEXT_DESTINATION)))
        .addMethod(
          getSubmitTransitionMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              DRL.grpc.DispatchTransition,
              DRL.grpc.TransitionAck>(
                service, METHODID_SUBMIT_TRANSITION)))
        .addMethod(
          getFinalizeRolloutMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              DRL.grpc.FinalizeRolloutRequest,
              DRL.grpc.FinalizeRolloutResponse>(
                service, METHODID_FINALIZE_ROLLOUT)))
        .addMethod(
          getGetTrainingStatusMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              DRL.grpc.TrainingStatusRequest,
              DRL.grpc.TrainingStatusResponse>(
                service, METHODID_GET_TRAINING_STATUS)))
        .addMethod(
          getGetTrainingStateMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              DRL.grpc.TrainingStateRequest,
              DRL.grpc.TrainingStateResponse>(
                service, METHODID_GET_TRAINING_STATE)))
        .build();
  }

  private static abstract class DispatchServiceBaseDescriptorSupplier
      implements io.grpc.protobuf.ProtoFileDescriptorSupplier, io.grpc.protobuf.ProtoServiceDescriptorSupplier {
    DispatchServiceBaseDescriptorSupplier() {}

    @java.lang.Override
    public com.google.protobuf.Descriptors.FileDescriptor getFileDescriptor() {
      return DRL.grpc.DispatchProto.getDescriptor();
    }

    @java.lang.Override
    public com.google.protobuf.Descriptors.ServiceDescriptor getServiceDescriptor() {
      return getFileDescriptor().findServiceByName("DispatchService");
    }
  }

  private static final class DispatchServiceFileDescriptorSupplier
      extends DispatchServiceBaseDescriptorSupplier {
    DispatchServiceFileDescriptorSupplier() {}
  }

  private static final class DispatchServiceMethodDescriptorSupplier
      extends DispatchServiceBaseDescriptorSupplier
      implements io.grpc.protobuf.ProtoMethodDescriptorSupplier {
    private final java.lang.String methodName;

    DispatchServiceMethodDescriptorSupplier(java.lang.String methodName) {
      this.methodName = methodName;
    }

    @java.lang.Override
    public com.google.protobuf.Descriptors.MethodDescriptor getMethodDescriptor() {
      return getServiceDescriptor().findMethodByName(methodName);
    }
  }

  private static volatile io.grpc.ServiceDescriptor serviceDescriptor;

  public static io.grpc.ServiceDescriptor getServiceDescriptor() {
    io.grpc.ServiceDescriptor result = serviceDescriptor;
    if (result == null) {
      synchronized (DispatchServiceGrpc.class) {
        result = serviceDescriptor;
        if (result == null) {
          serviceDescriptor = result = io.grpc.ServiceDescriptor.newBuilder(SERVICE_NAME)
              .setSchemaDescriptor(new DispatchServiceFileDescriptorSupplier())
              .addMethod(getGetNextDestinationMethod())
              .addMethod(getSubmitTransitionMethod())
              .addMethod(getFinalizeRolloutMethod())
              .addMethod(getGetTrainingStatusMethod())
              .addMethod(getGetTrainingStateMethod())
              .build();
        }
      }
    }
    return result;
  }
}
