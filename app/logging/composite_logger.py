from typing import Any

from app.logging.base import BaseLogger


class CompositeLogger(BaseLogger):
	def __init__(self, loggers: list[BaseLogger]) -> None:
		self.loggers = loggers

	def info(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		for logger in self.loggers:
			logger.info(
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
		for logger in self.loggers:
			logger.warning(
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
		for logger in self.loggers:
			logger.error(
				message=message,
				process_name=process_name,
				document_id=document_id,
				context=context
			)