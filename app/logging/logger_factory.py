from sqlalchemy.orm import Session

from app.logging.composite_logger import CompositeLogger
from app.logging.file_logger import FileLogger
from app.logging.process_journal_logger import ProcessJournalLogger


def create_application_logger(database_session: Session) -> CompositeLogger:
	return CompositeLogger(
		loggers=[
			FileLogger(),
			ProcessJournalLogger(database_session=database_session)
		]
	)