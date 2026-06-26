import logging
import grpc
from app.core.config import settings

# Since protos are compiled directly to /app (which is in PYTHONPATH)
import auth_pb2
import auth_pb2_grpc

logger = logging.getLogger(__name__)


def validate_user_id(user_id: str) -> dict:
    """Connect to Auth gRPC server to check if user exists, is active, and retrieve roles."""
    channel = grpc.insecure_channel(settings.AUTH_GRPC_SERVER)
    client = auth_pb2_grpc.AuthServiceStub(channel)
    try:
        response = client.ValidateUser(
            auth_pb2.ValidateUserRequest(user_id=user_id),
            timeout=2.0
        )
        return {
            "exists": response.exists,
            "is_active": response.is_active,
            "roles": list(response.roles)
        }
    except grpc.RpcError as e:
        logger.error(f"Auth gRPC call failed to server {settings.AUTH_GRPC_SERVER}: {e}")
        return {
            "exists": False,
            "is_active": False,
            "roles": []
        }
