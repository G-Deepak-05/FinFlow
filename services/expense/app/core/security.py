import logging
from typing import List, Optional
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import httpx
import jwt
from app.core.config import settings

logger = logging.getLogger(__name__)
security = HTTPBearer()

_public_key_pem: Optional[str] = None


def get_auth_public_key() -> str:
    """Fetch public key from Auth Service for signature validation, with local caching."""
    global _public_key_pem
    if _public_key_pem:
        return _public_key_pem

    # Attempt to fetch from Auth service
    url = f"http://{settings.AUTH_GRPC_SERVER.split(':')[0]}:8000/api/v1/auth/public-key"
    try:
        response = httpx.get(url, timeout=3.0)
        if response.status_code == 200:
            _public_key_pem = response.text
            return _public_key_pem
    except Exception as e:
        logger.error(f"Failed to fetch public key from Auth service at {url}: {e}")

    # Fallback to local cert file if mounted/present
    fallback_path = "../auth/certs/public_key.pem"
    try:
        with open(fallback_path, "r") as f:
            _public_key_pem = f.read()
            return _public_key_pem
    except Exception:
        pass

    raise RuntimeError("Auth public key could not be retrieved")


class CurrentUser:
    def __init__(self, user_id: str, roles: List[str]):
        self.id = user_id
        self.roles = roles


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> CurrentUser:
    token = credentials.credentials
    try:
        pub_key = get_auth_public_key()
        payload = jwt.decode(token, pub_key, algorithms=["RS256"])
        user_id = payload.get("sub")
        roles = payload.get("roles", [])
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token payload is missing subject ID",
            )
        return CurrentUser(user_id=user_id, roles=roles)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token signature has expired",
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {str(e)}",
        )
