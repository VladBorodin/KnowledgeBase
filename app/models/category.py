import time
from sqlalchemy import Integer, Column, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base
# from app.models.department import Department
from app.models.knowledge_base import KnowledgeBase

def now_epoch() -> int:
	return int(time.time())

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey('departments.id'))
    department = relationship("Department", back_populates="categories")
    knowledge_items = relationship("KnowledgeBase", back_populates="category")
    title = Column(String, nullable=True)
    created_at = Column(Integer, nullable=False, default=now_epoch)
    updated_at = Column(Integer)