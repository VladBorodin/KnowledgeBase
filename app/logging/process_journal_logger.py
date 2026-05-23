from typing import Any

from sqlalchemy.orm import Session

from app.logging.base import BaseLogger
from app.models.process_journal import ProcessJournal


class ProcessJournalLogger(BaseLogger):
	def __init__(self, database_session: Session) -> None:
		self.database_session = database_session

	def info(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self._write(
			level="info",
			message=message,
			process_name=process_name,
			document_id=document_id,
			context=context
		)

	def warning(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self._write(
			level="warning",
			message=message,
			process_name=process_name,
			document_id=document_id,
			context=context
		)

	def error(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self._write(
			level="error",
			message=message,
			process_name=process_name,
			document_id=document_id,
			context=context
		)

	def _write(
		self,
		level: str,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		process_journal_record = ProcessJournal(
			process_name=process_name,
			document_id=document_id,
			level=level,
			message=message,
			context=context
		)

		try:
			self.database_session.add(process_journal_record)
			self.database_session.commit()
		except Exception:
			self.database_session.rollback()
			raise