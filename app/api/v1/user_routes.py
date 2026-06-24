from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.core.database import get_db
from app.schemas.user_schema import UserResponse
from app.services.user_service import UserService

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user=Depends(get_current_user)
):
    return current_user

