from sqlalchemy.orm import Session
from datetime import datetime

from app.models.chat import Chat
from app.models.users_chats import UsersChats
from app.schemas.chat import ChatCreate, ChatEnter

class ChatService:
    
    @staticmethod
    def get_chats(db: Session, skip: int = 0, limit: int = 50):
        return db.query(Chat).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_direct_chat(db: Session, chat_in: ChatCreate):
        chat = Chat(
            title = chat_in.title,
            chat_type = chat_in.chat_type
        )

        db.add(chat)
        db.commit()
        db.refresh(chat)

        users_chats_from = UsersChats(
            user_id = chat_in.from_user_id,
            chat_id = chat.id
        )

        db.add(users_chats_from)
        db.commit()
        db.refresh(users_chats_from)

        if chat.chat_type == 0:
            users_chats_to = UsersChats(
                user_id = chat_in.to_user_id,
                chat_id = chat.id
            )

            db.add(users_chats_to)
            db.commit()
            db.refresh(users_chats_to)
        
        return chat

    @staticmethod
    def enter_user_chat(db: Session, enter_user: ChatEnter) -> bool:
        # Достать чат и проверить что это группа или канал
        chat = db.query(Chat).filter(enter_user.chat_id == Chat.id).first()
        if chat.chat_type == 0:
            return False

        # Добавить пользователя в чат
        users_chats = UsersChats(
            user_id = enter_user.user_id,
            chat_id = chat.id
        )

        db.add(users_chats)
        db.commit()
        return True