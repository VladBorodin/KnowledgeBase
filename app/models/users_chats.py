import time

from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.session import Base


def now_epoch() -> int:
	return int(time.time())


class UsersChats(Base):
	__tablename__ = "users_chats"
	__table_args__ = (
		UniqueConstraint("user_id", "chat_id", name="uq_users_chats_user_chat"),
	)

	id = Column(Integer, primary_key=True, index=True)

	user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
	chat_id = Column(Integer, ForeignKey("chats.id", ondelete="CASCADE"), nullable=False, index=True)

	created_at = Column(Integer, nullable=False, default=now_epoch)

	user = relationship("User", back_populates="users_chats")
	chat = relationship("Chat", back_populates="users_chats")