from typing import Optional
from fastapi import Depends, HTTPException, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ..core.security import decode_token, TokenData, verify_api_key
from ..core.config import get_settings
from ..db.database import get_db
from ..db.models import User, APIKeyDB

settings = get_settings()
security = HTTPBearer(auto_error=False)


class CurrentUser:
    def __init__(self, user_id: str, org_id: str, roles: list[str] = None):
        self.user_id = user_id
        self.org_id = org_id
        self.roles = roles or []
    
    def has_role(self, role: str) -> bool:
        return role in self.roles or "admin" in self.roles


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> CurrentUser:
    if credentials:
        token_data = decode_token(credentials.credentials)
        if token_data:
            return CurrentUser(
                user_id=token_data.user_id,
                org_id=token_data.org_id,
                roles=token_data.roles,
            )
    
    if x_api_key:
        api_key_record = db.query(APIKeyDB).filter(
            APIKeyDB.key_hash.isnot(None)
        ).all()
        
        for record in api_key_record:
            if verify_api_key(x_api_key, record.key_hash):
                user = db.query(User).filter(User.id == record.user_id).first()
                if user and user.is_active:
                    return CurrentUser(
                        user_id=record.user_id,
                        org_id=record.org_id,
                        roles=record.scopes,
                    )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> Optional[CurrentUser]:
    try:
        return await get_current_user(credentials, x_api_key, db)
    except HTTPException:
        return None


def require_role(role: str):
    async def role_checker(user: CurrentUser = Depends(get_current_user)):
        if not user.has_role(role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{role}' required"
            )
        return user
    return role_checker
