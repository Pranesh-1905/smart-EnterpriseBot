from pydantic import BaseModel
from datetime import datetime


class ConversationCreate(BaseModel):
    title: str


class ConversationResponse(BaseModel):
    id: str
    user_id: str
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateSessionTitleRequest(BaseModel):
    title: str