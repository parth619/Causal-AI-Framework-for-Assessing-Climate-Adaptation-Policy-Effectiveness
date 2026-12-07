"""
CAFE-MH Authentication & User Management Service
"""

from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Depends
from backend.app.models.entities import User
from backend.app.core.security import verify_password, get_password_hash, create_access_token, decode_token, oauth2_scheme
from backend.app.models.database import get_db
from backend.app.schemas.api import LoginRequest, UserCreate

class AuthService:
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    def create_user(db: Session, user_in: UserCreate) -> User:
        existing = db.query(User).filter(User.email == user_in.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="User with this email already exists.")
        user = User(
            email=user_in.email,
            hashed_password=get_password_hash(user_in.password),
            full_name=user_in.full_name,
            role=user_in.role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_current_user(token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Optional[User]:
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication credentials were not provided."
            )
            
        payload = decode_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token."
            )
        email = payload.get("sub")
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return user

    @staticmethod
    def seed_default_user_if_missing(db: Session) -> User:
        admin_user = db.query(User).filter(User.email == "researcher@cafe-mh.gov.in").first()
        if not admin_user:
            admin_user = User(
                email="researcher@cafe-mh.gov.in",
                hashed_password=get_password_hash("Research@2026"),
                full_name="Lead Climate & Policy Researcher",
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
        return admin_user
