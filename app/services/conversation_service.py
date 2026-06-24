from sqlalchemy.orm import Session

from app.models.conversation_model import Conversation
from app.models.message_model import Message


class ConversationService:

    @staticmethod
    def create_conversation(
        db: Session,
        user_id: int,
        title: str
    ):
        conversation = Conversation(
            user_id=user_id,
            title=title
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return conversation

    @staticmethod
    def get_user_conversations(
        db: Session,
        user_id: int
    ):
        return (
            db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.created_at.desc())
            .all()
        )

    @staticmethod
    def get_conversation(
        db: Session,
        conversation_id: int
    ):
        return (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

    @staticmethod
    def save_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str
    ):
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        db.add(message)
        db.commit()
        db.refresh(message)

        return message

    @staticmethod
    def get_chat_history(
        db: Session,
        conversation_id: int
    ):
        return (
            db.query(Message)
            .filter(
                Message.conversation_id == conversation_id
            )
            .order_by(Message.created_at.asc())
            .all()
        )
    @staticmethod
    def get_recent_messages(
        db,
        conversation_id: int,
        limit: int = 10
    ):
        messages = (
            db.query(Message)
            .filter(
                Message.conversation_id == conversation_id
            )
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )

        return list(reversed(messages))