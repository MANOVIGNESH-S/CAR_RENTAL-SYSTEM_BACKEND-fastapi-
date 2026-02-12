import grpc
from concurrent import futures
import time
from app.grpc.generated import payment_pb2_grpc
from app.grpc.services.payment_grpc_service import PaymentGRPCService


def serve():
    """Start gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Register payment service
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(PaymentGRPCService(), server)
    
    # Listen on port 50051
    server.add_insecure_port('[::]:50051')
    
    print("gRPC Payment Service started on port 50051")
    server.start()
    
    try:
        while True:
            time.sleep(86400)  
    except KeyboardInterrupt:
        server.stop(0)
        print("\ngRPC server stopped")


if __name__ == '__main__':
    serve()