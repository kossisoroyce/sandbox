from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
import secrets

from .config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenData(BaseModel):
    user_id: str
    org_id: str
    roles: list[str] = []
    exp: datetime


class APIKey(BaseModel):
    key_id: str
    key_hash: str
    org_id: str
    user_id: str
    name: str
    scopes: list[str]
    created_at: datetime
    expires_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None


def create_access_token(
    user_id: str,
    org_id: str,
    roles: list[str] = None,
    expires_delta: Optional[timedelta] = None
) -> str:
    expire = datetime.utcnow() + (
        expires_delta or timedelta(hours=settings.jwt_expiration_hours)
    )
    to_encode = {
        "sub": user_id,
        "org_id": org_id,
        "roles": roles or [],
        "exp": expire,
        "iat": datetime.utcnow(),
    }
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[TokenData]:
    try:
        payload = jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
        return TokenData(
            user_id=payload.get("sub"),
            org_id=payload.get("org_id"),
            roles=payload.get("roles", []),
            exp=datetime.fromtimestamp(payload.get("exp")),
        )
    except JWTError:
        return None


def generate_api_key() -> tuple[str, str]:
    """Generate API key and return (raw_key, key_hash)."""
    raw_key = f"sbx_{secrets.token_urlsafe(32)}"
    key_hash = pwd_context.hash(raw_key)
    return raw_key, key_hash


def verify_api_key(raw_key: str, key_hash: str) -> bool:
    return pwd_context.verify(raw_key, key_hash)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
