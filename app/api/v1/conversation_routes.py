from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user

from app.schemas.conversation_schema import (
    ConversationCreate,
    ConversationResponse,
    UpdateSessionTitleRequest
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
    "/{session_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    session_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return ConversationService.get_chat_history(
        db=db,
        session_id=session_id
    )


@router.put(
    "/{session_id}/title",
    response_model=ConversationResponse
)
def update_title(
    session_id: str,
    payload: UpdateSessionTitleRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        updated = ConversationService.update_session_title(
            db=db,
            session_id=session_id,
            title=payload.title,
            user_id=current_user.id
        )
        if not updated:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return updated
    except Exception as e:
        if "Unauthorized" in str(e):
            raise HTTPException(status_code=403, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))


@router.delete(
    "/{session_id}"
)
def delete_conversation(
    session_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = ConversationService.delete_session(
            db=db,
            session_id=session_id,
            user_id=current_user.id
        )
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return {"message": "Conversation deleted successfully", "session_id": session_id}
    except Exception as e:
        if "Unauthorized" in str(e):
            raise HTTPException(status_code=403, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))