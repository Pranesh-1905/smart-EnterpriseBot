from passlib.context import CryptContext
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)
class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
    @staticmethod
    def authenticate_user(db, email: str, password: str):   
        from app.services.user_service import UserService
        user = UserService.get_user_by_email(db, email)
        if not user:
            return None
        if not AuthService.verify_password(password, user.password):
            return None
        return user