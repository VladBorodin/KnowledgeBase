import time

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base


def now_epoch() -> int:
	return int(time.time())


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    text_message = Column(String, nullable=False)
    # from_user = Column(User, index=True, nullable=False)
    from_user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    # to_user = Column(User, index=True, nullable=False)
    # to_user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    to_chat_id = Column(Integer, ForeignKey("chats.id"), index=True, nullable=False)
    created_at = Column(Integer, nullable=False, default=now_epoch)

    from_user = relationship("User", back_populates="messages")
    chat = relationship("Chat", back_populates="messages", foreign_keys=[to_chat_id])