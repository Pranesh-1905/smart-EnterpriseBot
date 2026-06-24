from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user

from app.schemas.chatbot_schema import (
    ChatRequest,
    ChatResponse
)

from app.services.chatbot_service import ChatbotService

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"]
)


@router.post(
    "/",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    result = ChatbotService.process_message(
        db=db,
        user_id=current_user.id,
        message=request.message,
        conversation_id=request.conversation_id,
    )

    return ChatResponse(
        conversation_id=result["conversation_id"],
        detected_tag=result["detected_tag"],
        response=result["response"]
    )
