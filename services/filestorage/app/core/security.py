import base64
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Union
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import jwt
import bcrypt
from app.core.config import settings

# Global variables for keys
_private_key_pem: Optional[str] = None
_public_key_pem: Optional[str] = None
_jwks: Optional[Dict[str, Any]] = None
_kid: str = "finflow-auth-key"


def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")
    hashed_bytes = hashed_password.encode("utf-8")
    try:
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except ValueError:
        return False


def int_to_base64url(val: int) -> str:
    """Helper to convert an integer to a URL-safe base64-encoded string without padding."""
    val_bytes = val.to_bytes((val.bit_length() + 7) // 8, byteorder="big")
    return base64.urlsafe_b64encode(val_bytes).decode("utf-8").rstrip("=")


def init_keys() -> None:
    """Ensure RSA keys exist and load them into memory."""
    global _private_key_pem, _public_key_pem, _jwks
    
    priv_path = settings.JWT_PRIVATE_KEY_PATH
    pub_path = settings.JWT_PUBLIC_KEY_PATH
    
    # Ensure directory exists
    for path in [priv_path, pub_path]:
        dir_name = os.path.dirname(path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)
            
    # Generate keys if they do not exist
    if not os.path.exists(priv_path) or not os.path.exists(pub_path):
        # Generate 2048-bit RSA key pair
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        
        # Serialize private key to PEM
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        # Serialize public key to PEM
        public_key = private_key.public_key()
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        # Write to files
        with open(priv_path, "wb") as f:
            f.write(private_pem)
        with open(pub_path, "wb") as f:
            f.write(public_pem)
            
    # Load keys from files
    with open(priv_path, "r") as f:
        _private_key_pem = f.read()
    with open(pub_path, "r") as f:
        _public_key_pem = f.read()
        
    # Generate JWKS
    pub_key_obj = serialization.load_pem_public_key(_public_key_pem.encode("utf-8"))
    if isinstance(pub_key_obj, rsa.RSAPublicKey):
        numbers = pub_key_obj.public_numbers()
        n = int_to_base64url(numbers.n)
        e = int_to_base64url(numbers.e)
        
        _jwks = {
            "keys": [
                {
                    "kty": "RSA",
                    "alg": "RS256",
                    "use": "sig",
                    "kid": _kid,
                    "n": n,
                    "e": e
                }
            ]
        }
    else:
        raise ValueError("Invalid RSA public key file")


def get_private_key() -> str:
    if _private_key_pem is None:
        init_keys()
    assert _private_key_pem is not None
    return _private_key_pem


def get_public_key() -> str:
    if _public_key_pem is None:
        init_keys()
    assert _public_key_pem is not None
    return _public_key_pem


def get_jwks() -> Dict[str, Any]:
    if _jwks is None:
        init_keys()
    assert _jwks is not None
    return _jwks


def create_access_token(
    subject: Union[str, Any], roles: List[str], expires_delta: Optional[timedelta] = None
) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    payload = {
        "sub": str(subject),
        "roles": roles,
        "type": "access",
        "exp": int(expire.timestamp()),
        "iat": int(datetime.now(timezone.utc).timestamp()),
    }
    
    headers = {"kid": _kid}
    
    return jwt.encode(
        payload,
        get_private_key(),
        algorithm="RS256",
        headers=headers
    )


def create_refresh_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        
    payload = {
        "sub": str(subject),
        "type": "refresh",
        "exp": int(expire.timestamp()),
        "iat": int(datetime.now(timezone.utc).timestamp()),
    }
    
    headers = {"kid": _kid}
    
    return jwt.encode(
        payload,
        get_private_key(),
        algorithm="RS256",
        headers=headers
    )


def decode_token(token: str) -> Dict[str, Any]:
    """Decode and validate a token using the public key."""
    return jwt.decode(
        token,
        get_public_key(),
        algorithms=["RS256"]
    )
