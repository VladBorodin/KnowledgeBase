import time
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
	return int(time.time())


class Position(Base):
	__tablename__ = "positions"

	id = Column(Integer, primary_key=True, index=True)
	title = Column(String, nullable=False)

	department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
	department = relationship("Department", back_populates="positions")

	users = relationship("User", back_populates="position")

	created_at = Column(Integer, nullable=False, default=now_epoch)
	updated_at = Column(Integer)