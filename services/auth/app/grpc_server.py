import sys
from pathlib import Path
from concurrent import futures
import grpc

# Add app and root to python path
sys.path.append(str(Path(__file__).resolve().parents[2]))

import auth_pb2
import auth_pb2_grpc
from app.core.database import SessionLocal
from app.models.user import User


class AuthServiceServicer(auth_pb2_grpc.AuthServiceServicer):
    def ValidateUser(self, request, context):
        db = SessionLocal()
        try:
            user_id = request.user_id
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return auth_pb2.ValidateUserResponse(exists=False, is_active=False, roles=[])
            return auth_pb2.ValidateUserResponse(
                exists=True,
                is_active=user.is_active,
                roles=user.roles
            )
        except Exception as e:
            context.set_details(f"Internal error: {str(e)}")
            context.set_code(grpc.StatusCode.INTERNAL)
            return auth_pb2.ValidateUserResponse(exists=False, is_active=False, roles=[])
        finally:
            db.close()


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(AuthServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    print("gRPC server starting on port 50051...")
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
