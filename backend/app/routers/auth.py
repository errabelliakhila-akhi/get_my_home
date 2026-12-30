"""Register, login and current user."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models import User
from app.schemas.common import error_responses
from app.schemas.user import TokenResponse, UserLogin, UserRegister, UserResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register", response_model=UserResponse, status_code=201,
    summary="Register a new user",
    description="Create an account. New accounts always get the USER role.",
    responses=error_responses(409, 422),
)
def register(data: UserRegister, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(
        full_name=data.full_name, email=email, phone=data.phone,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post(
    "/login", response_model=TokenResponse,
    summary="Log in and receive a JWT token",
    description="Send the token on later requests as `Authorization: Bearer <token>`.",
    responses=error_responses(401, 422),
)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    # Same message for both cases so nobody can discover which emails exist
    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(401, "Incorrect email or password")
    return TokenResponse(access_token=create_access_token(user.id), user=user)


@router.get(
    "/me", response_model=UserResponse,
    summary="Get my profile",
    description="Return the profile of the logged-in user.",
    responses=error_responses(401),
)
def me(user: User = Depends(get_current_user)):
    return user
