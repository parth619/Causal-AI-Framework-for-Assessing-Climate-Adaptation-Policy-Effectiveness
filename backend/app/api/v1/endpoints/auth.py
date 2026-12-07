"""
CAFE-MH Auth & User Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.models.entities import User
from backend.app.schemas.api import LoginRequest, TokenSchema, UserCreate, UserResponse
from backend.app.services.auth_service import AuthService
from backend.app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenSchema)
def login(creds: LoginRequest, db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, creds.email, creds.password)
    if not user:
        # If default researcher doesn't exist yet in fresh DB, seed it automatically
        if creds.email == "researcher@cafe-mh.gov.in" and creds.password == "Research@2026":
            user = AuthService.seed_default_user_if_missing(db)
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
            
    token = create_access_token(subject=user.email, role=user.role)
    return TokenSchema(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role
    )

@router.post("/signup", response_model=TokenSchema)
def signup(user_in: UserCreate, db: Session = Depends(get_db)):
    user = AuthService.create_user(db, user_in)
    token = create_access_token(subject=user.email, role=user.role)
    return TokenSchema(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role
    )

@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    user = AuthService.create_user(db, user_in)
    return user

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(user: User = Depends(AuthService.get_current_user)):
    return user
