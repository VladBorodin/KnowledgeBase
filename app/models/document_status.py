import time
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base

def now_epoch() -> int:
    return int(time.time())

class DocumentStatus(Base):
    __tablename__ = 'document_statuses'

    id = Column(Integer, primary_key=True, index=True)
    status_title = Column(String(20), nullable=False)

    created_at = Column(Integer, nullable=False, default=now_epoch)
    updated_at = Column(Integer)