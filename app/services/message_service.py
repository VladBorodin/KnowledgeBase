from sqlalchemy.orm import Session
from app.models.message import Message
from datetime import datetime
from app.schemas.message import MessageCreate

class MessageService:
    
    @staticmethod
    def get_messages(db: Session, skip: int = 0, limit: int = 50):
        return db.query(Message).offset(skip).limit(limit).all()

    @staticmethod
    def get_message_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 0):
        return db.query(Message).filter(Message.from_user_id == user_id).offset(skip).limit(limit).all()
    
    @staticmethod
    def set_message_to_user(db: Session, message_in: MessageCreate):
        message = Message(
            from_user_id = message_in.from_user_id,
            to_chat_id = message_in.to_chat_id,
            text_message = message_in.text_message,
            created_at = datetime.now().timestamp()
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message
