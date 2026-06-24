from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user

from app.schemas.conversation_schema import (
    ConversationCreate,
    ConversationResponse
)

from app.schemas.message_schema import MessageResponse

from app.services.conversation_service import ConversationService


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)




@router.get("/", response_model=list[ConversationResponse])
def get_conversations(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return ConversationService.get_user_conversations(
        db=db,
        user_id=current_user.id
    )




@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return ConversationService.get_chat_history(
        db=db,
        conversation_id=conversation_id
    )