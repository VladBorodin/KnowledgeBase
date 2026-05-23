import logging
from pathlib import Path
from typing import Any

from app.logging.base import BaseLogger


class FileLogger(BaseLogger):
	def __init__(self, logs_directory: str = "logs") -> None:
		self.logs_directory = Path(logs_directory)
		self.logs_directory.mkdir(parents=True, exist_ok=True)

		self.info_logger = self._create_logger(
			logger_name="app_info_logger",
			file_name="info.log",
			level=logging.INFO
		)

		self.warning_logger = self._create_logger(
			logger_name="app_warning_logger",
			file_name="warning.log",
			level=logging.WARNING
		)

		self.error_logger = self._create_logger(
			logger_name="app_error_logger",
			file_name="error.log",
			level=logging.ERROR
		)

	def info(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self.info_logger.info(
			self._format_message(
				message=message,
				process_name=process_name,
				document_id=document_id,
				context=context
			)
		)

	def warning(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self.warning_logger.warning(
			self._format_message(
				message=message,
				process_name=process_name,
				document_id=document_id,
				context=context
			)
		)

	def error(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		self.error_logger.error(
			self._format_message(
				message=message,
				process_name=process_name,
				document_id=document_id,
				context=context
			)
		)

	def _create_logger(
		self,
		logger_name: str,
		file_name: str,
		level: int
	) -> logging.Logger:
		logger = logging.getLogger(logger_name)
		logger.setLevel(level)
		logger.propagate = False

		if logger.handlers:
			return logger

		file_handler = logging.FileHandler(
			self.logs_directory / file_name,
			encoding="utf-8"
		)

		file_handler.setLevel(level)

		formatter = logging.Formatter(
			"%(asctime)s [%(levelname)s] %(message)s"
		)

		file_handler.setFormatter(formatter)
		logger.addHandler(file_handler)

		return logger

	def _format_message(
		self,
		message: str,
		process_name: str,
		document_id: int | None,
		context: dict[str, Any] | None
	) -> str:
		return (
			f"process_name={process_name}; "
			f"document_id={document_id}; "
			f"message={message}; "
			f"context={context or {}}"
		)