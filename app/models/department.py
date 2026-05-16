import time

from app.db.session import Base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship


def now_epoch() -> int:
	return int(time.time())


class Department(Base):
	__tablename__ = "departments"

	id = Column(Integer, primary_key=True, index=True)
	title = Column(String, nullable=False)
	created_at = Column(Integer, nullable=False, default=now_epoch)
	updated_at = Column(Integer)

	categories = relationship("Category", back_populates="department", cascade="all, delete-orphan")
	positions = relationship("Position", back_populates="department", cascade="all, delete-orphan")
	users = relationship("User", back_populates="department")