import time
import enum

from sqlalchemy import Integer, Column, String, SmallInteger
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
	return int(time.time())

class ChatType(enum.IntEnum):
	DIRECT = 0
	GROUP = 1
	CHANNEL = 2
	# Если понадобится:		
	# SUPPORT = 3

class Chat(Base):
	__tablename__ = "chats"

	id = Column(Integer, primary_key=True, index=True)
	# Для группового чата хранится название
	# Для direct можно оставлять NULL
	title = Column(String, nullable=True)

	# Тип чата:
	# 1 - direct (личный 1:1)
	# 2 - group (групповой)
	chat_type = Column(
		SmallInteger,
		nullable=False,
		default=int(ChatType.DIRECT),
		index=True
	)
	
	# Unix timestamp (секунды)
	created_at = Column(Integer, nullable=False, default=now_epoch)

	# Связь со смежной таблицей users_chats
	users_chats = relationship(
		"UsersChats",
		back_populates="chat",
		cascade="all, delete-orphan"
	)

	# Связь с сообщениями
	messages = relationship(
		"Message",
		back_populates="chat",
		cascade="all, delete-orphan"
	)