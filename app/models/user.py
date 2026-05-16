import time
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
	return int(time.time())

class User(Base):
	__tablename__ = "users"

	id = Column(Integer, primary_key=True, index=True)
	email = Column(String, unique=True, index=True, nullable=False)
	username = Column(String, unique=True, index=True, nullable=False)
	hash_password = Column(String, nullable=False)
	created_at = Column(Integer, nullable=False, default=now_epoch)
	# связь со смежной таблицей users_chats
	users_chats = relationship("UsersChats", back_populates="user", cascade="all, delete-orphan")
	# связь с сообщениями (отправитель)
	messages = relationship("Message", back_populates="from_user", cascade="all, delete-orphan")
	
	department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
	position_id = Column(Integer, ForeignKey("positions.id"), nullable=True)

	department = relationship("Department", back_populates="users")
	position = relationship("Position", back_populates="users")