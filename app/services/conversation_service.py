from sqlalchemy.orm import Session
from datetime import datetime

from app.models.conversation_model import Conversation


class ConversationService:

    @staticmethod
    def create_conversation(
        db: Session,
        user_id: str,
        title: str
    ):
        conversation = Conversation(
            user_id=user_id,
            title=title,
            messages=[]
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return conversation

    @staticmethod
    def get_user_conversations(
        db: Session,
        user_id: str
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
        session_id: str
    ):
        return (
            db.query(Conversation)
            .filter(Conversation.id == session_id)
            .first()
        )

    @staticmethod
    def save_message(
        db: Session,
        session_id: str,
        role: str,
        content: str
    ):
        conversation = ConversationService.get_conversation(db, session_id)
        if not conversation:
            raise Exception("Conversation not found")

        if conversation.messages is None:
            conversation.messages = []

        new_msg = {
            "role": role,
            "content": content,
            "created_at": datetime.utcnow().isoformat()
        }

        updated_messages = list(conversation.messages)
        updated_messages.append(new_msg)
        conversation.messages = updated_messages

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        class MockMessage:
            def __init__(self, id, session_id, role, content, created_at):
                self.id = id
                self.session_id = session_id
                self.role = role
                self.content = content
                self.created_at = created_at

        return MockMessage(
            id=len(updated_messages),
            session_id=session_id,
            role=role,
            content=content,
            created_at=datetime.fromisoformat(new_msg["created_at"])
        )

    @staticmethod
    def get_chat_history(
        db: Session,
        session_id: str
    ):
        conversation = ConversationService.get_conversation(db, session_id)
        if not conversation or not conversation.messages:
            return []

        history = []
        for idx, msg in enumerate(conversation.messages):
            created_at_str = msg.get("created_at")
            if created_at_str:
                try:
                    created_at = datetime.fromisoformat(created_at_str)
                except ValueError:
                    created_at = datetime.utcnow()
            else:
                created_at = datetime.utcnow()

            class MockMessage:
                def __init__(self, id, session_id, role, content, created_at):
                    self.id = id
                    self.session_id = session_id
                    self.role = role
                    self.content = content
                    self.created_at = created_at

            history.append(MockMessage(
                id=idx + 1,
                session_id=session_id,
                role=msg.get("role"),
                content=msg.get("content"),
                created_at=created_at
            ))
        return history

    @staticmethod
    def get_recent_messages(
        db: Session,
        session_id: str,
        limit: int = 10
    ):
        history = ConversationService.get_chat_history(db, session_id)
        return history[-limit:]

    @staticmethod
    def update_session_title(
        db: Session,
        session_id: str,
        title: str,
        user_id: str
    ):
        conversation = ConversationService.get_conversation(db, session_id)
        if not conversation:
            return None
        if conversation.user_id != user_id:
            raise Exception("Unauthorized conversation access")

        conversation.title = title
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def delete_session(
        db: Session,
        session_id: str,
        user_id: str
    ) -> bool:
        conversation = ConversationService.get_conversation(db, session_id)
        if not conversation:
            return False
        if conversation.user_id != user_id:
            raise Exception("Unauthorized conversation access")

        db.delete(conversation)
        db.commit()
        return True