import time
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
    return int(time.time())

class Document(Base):
    __tablename__ = 'documents'

    id = Column(Integer, primary_key=True, index=True)
    document_uuid = Column(String(36), nullable=False)
    document_title = Column(String(255), nullable=False)
    document_type = Column(String(10), nullable=False)
    document_size = Column(Integer, nullable=False, default=0)
    document_filename = Column(String(255), nullable=False)
    document_file_path = Column(String(255), nullable=False)
    document_status_id = Column(Integer, nullable=False)
    author_id = Column(Integer, nullable=False)


    document_department_id = Column(Integer, nullable=False)
    # department = relationship("Department", back_populates="documents")
   
    # documents = relationship("User", back_populates="document")

    created_at = Column(Integer, nullable=False, default=now_epoch)
    updated_at = Column(Integer)
