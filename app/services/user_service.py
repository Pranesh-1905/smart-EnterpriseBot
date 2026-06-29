from sqlalchemy.orm import Session

from app.models.user_model import User
from app.schemas.user_schema import UserCreate
from app.services.auth_service import AuthService


class UserService:
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        user = User(
            username=user_create.username,
            email=user_create.email,
            password=AuthService.hash_password(user_create.password)
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def list_users(db: Session, current_user_id: str):
        return (
            db.query(User)
            .filter(User.id != current_user_id)
            .order_by(User.username.asc())
            .all()
        )