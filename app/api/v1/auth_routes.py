from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.auth_service import AuthService
from app.schemas.auth_schema import UserLogin, TokenResponse
from app.schemas.user_schema import UserCreate
from app.core.security import create_access_token
from app.services.user_service import UserService
router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, user_login.email, user_login.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(
    {
        "sub": user.email
    }
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer"
    )
@router.post("/register", response_model=TokenResponse)
def register(user_create: UserCreate, db: Session = Depends(get_db)):
    existing_user = UserService.get_user_by_email(db, user_create.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = UserService.create_user(db, user_create)

    token = create_access_token(
        {
            "sub": user.email
        }
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer"
    )