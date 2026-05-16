import time
from sqlalchemy import Integer, Column, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
	return int(time.time())

class KnowledgeBase(Base):
	__tablename__ = "knowledge_bases"

	id = Column(Integer, primary_key=True, index=True)	
	title = Column(String, nullable=False)
	content = Column(String, nullable=False)
	category_id = Column(Integer, ForeignKey('categories.id'))
	category = relationship("Category", back_populates="knowledge_items")
	created_at = Column(Integer, nullable=False, default=now_epoch)
	updated_at = Column(Integer)

	is_manual = Column(Boolean, nullable=False, default=True)

	source_document_id = Column(Integer, nullable=True)
	# source_file_name = Column(String, nullable=True)
	# source_mime_type = Column(String, nullable=True)
	# source_version = Column(Integer, nullable=True)
	# source_hash = Column(String, nullable=True)

	created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)