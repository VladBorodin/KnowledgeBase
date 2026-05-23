# app/models/process_journal.py

from sqlalchemy import Column, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB

from app.db.base import Base


class ProcessJournal(Base):
	__tablename__ = "process_journal"

	id = Column(Integer, primary_key=True, index=True)

	process_name = Column(String(255), nullable=False)
	document_id = Column(Integer, nullable=True)

	level = Column(String(50), nullable=False)
	message = Column(Text, nullable=False)

	context = Column(JSONB, nullable=True)

	created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)