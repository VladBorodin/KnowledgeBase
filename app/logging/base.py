from abc import ABC, abstractmethod
from typing import Any


class BaseLogger(ABC):
	@abstractmethod
	def info(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		pass

	@abstractmethod
	def warning(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		pass

	@abstractmethod
	def error(
		self,
		message: str,
		process_name: str,
		document_id: int | None = None,
		context: dict[str, Any] | None = None
	) -> None:
		pass