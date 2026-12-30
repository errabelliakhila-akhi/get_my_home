"""Reusable FastAPI dependencies for authentication and roles."""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models import Role, User

# auto_error=False lets us return our own 401 and support optional login
bearer = HTTPBearer(auto_error=False, description="Paste the token returned by /auth/login")


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User | None:
    """The logged-in user, or None for visitors and invalid tokens."""
    if credentials is None:
        return None
    user_id = decode_access_token(credentials.credentials)
    return db.get(User, user_id) if user_id is not None else None


def get_current_user(user: User | None = Depends(get_optional_user)) -> User:
    if user is None:
        raise HTTPException(401, "Please log in to continue", headers={"WWW-Authenticate": "Bearer"})
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != Role.ADMIN:
        raise HTTPException(403, "Only an admin can do this")
    return user
