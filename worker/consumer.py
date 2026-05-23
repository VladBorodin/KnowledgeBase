import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Any

from confluent_kafka import Consumer, KafkaError, KafkaException
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db.session import SessionLocal
from app.enums.document_status import DocumentStatusId
from app.models.document import Document


logging.basicConfig(
	level=logging.INFO,
	format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger(__name__)


KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_DOCUMENTS_TOPIC", "documents")
KAFKA_GROUP_ID = os.getenv("KAFKA_GROUP_ID", "documents-consumer")


def create_consumer() -> Consumer:
	consumer_config = {
		"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
		"group.id": KAFKA_GROUP_ID,
		"auto.offset.reset": "earliest",
		"enable.auto.commit": False
	}

	return Consumer(consumer_config)


def deserialize_message(message_value: bytes) -> dict[str, Any]:
	try:
		decoded_message_value = message_value.decode("utf-8").strip()

		logger.info("Kafka raw message bytes: %r", message_value)
		logger.info("Kafka decoded message: %s", decoded_message_value)

		try:
			loaded_message = json.loads(decoded_message_value)

			if isinstance(loaded_message, dict):
				return loaded_message

			if isinstance(loaded_message, str):
				return {
					"file_path": loaded_message
				}

			raise ValueError(f"Неподдерживаемый формат JSON-сообщения: {type(loaded_message)}")

		except json.JSONDecodeError:
			return {
				"file_path": decoded_message_value
			}

	except Exception as exception:
		raise ValueError(f"Не удалось десериализовать сообщение Kafka: {exception}") from exception


def get_document_by_payload(database_session: Session, payload: dict[str, Any]) -> Document | None:
	document_id = payload.get("document_id")
	document_uuid = payload.get("document_uuid")

	file_path = payload.get("file_path")

	if file_path:
		return (
			database_session
			.query(Document)
			.filter(Document.document_file_path == str(file_path))
			.first()
		)

	if document_uuid:
		return (
			database_session
			.query(Document)
			.filter(Document.document_uuid == str(document_uuid))
			.first()
		)

	if document_id is None:
		return None

	try:
		numeric_document_id = int(document_id)

		return (
			database_session
			.query(Document)
			.filter(Document.id == numeric_document_id)
			.first()
		)
	except ValueError:
		return (
			database_session
			.query(Document)
			.filter(Document.document_uuid == str(document_id))
			.first()
		)


def download_document(path: str) -> bytes:
	project_root_path = Path(__file__).resolve().parents[1]
	normalized_document_path = Path(path.replace("\\", "/"))

	if normalized_document_path.is_absolute():
		document_path = normalized_document_path
	else:
		document_path = project_root_path / normalized_document_path

	logger.info("Путь документа из БД: %s", path)
	logger.info("Полный путь документа: %s", document_path.resolve())

	if not document_path.exists():
		raise FileNotFoundError(f"Файл не найден: {document_path.resolve()}")

	with open(document_path, "rb") as document_file:
		return document_file.read()


def process_document(file_content: bytes, document_id: int) -> dict[str, Any]:
	logger.info("Начата обработка документа id=%s, размер=%s байт", document_id, len(file_content))

	# Пока заглушка.
	# Потом здесь будет:
	# - извлечение текста;
	# - разбиение на чанки;
	# - отправка в ИИ;
	# - сохранение результата.

	return {
		"processed_size": len(file_content)
	}


def update_db_status(
	database_session: Session,
	document: Document,
	status_id: int
) -> None:
	document.document_status_id = status_id
	document.updated_at = int(time.time())

	database_session.add(document)
	database_session.commit()
	database_session.refresh(document)


def handle_message(payload: dict[str, Any]) -> None:
	database_session = SessionLocal()

	try:
		document = get_document_by_payload(database_session, payload)

		if document is None:
			raise ValueError(f"Документ не найден по сообщению: {payload}")

		if document.document_status_id == int(DocumentStatusId.PROCESSED):
			logger.info("Документ уже обработан, пропускаем id=%s", document.id)
			return

		update_db_status(
			database_session=database_session,
			document=document,
			status_id=int(DocumentStatusId.PROCESSING)
		)

		file_content = download_document(document.document_file_path)

		process_document(
			file_content=file_content,
			document_id=document.id
		)

		update_db_status(
			database_session=database_session,
			document=document,
			status_id=int(DocumentStatusId.PROCESSED)
		)

		logger.info("Документ успешно обработан id=%s", document.id)

	except Exception:
		database_session.rollback()
		logger.exception("Ошибка обработки документа. payload=%s", payload)

		try:
			if "document" in locals() and document is not None:
				update_db_status(
					database_session=database_session,
					document=document,
					status_id=int(DocumentStatusId.FAILED)
				)
		except Exception:
			logger.exception("Не удалось обновить статус документа на FAILED")

		raise

	finally:
		database_session.close()


def main() -> None:
	consumer = create_consumer()
	consumer.subscribe([KAFKA_TOPIC])

	logger.info("Обработчик документов запущен")
	logger.info("Kafka bootstrap servers: %s", KAFKA_BOOTSTRAP_SERVERS)
	logger.info("Kafka topic: %s", KAFKA_TOPIC)
	logger.info("Kafka group id: %s", KAFKA_GROUP_ID)

	try:
		while True:
			kafka_message = consumer.poll(timeout=1.0)

			if kafka_message is None:
				continue

			if kafka_message.error():
				if kafka_message.error().code() == KafkaError._PARTITION_EOF:
					continue

				raise KafkaException(kafka_message.error())

			try:
				payload = deserialize_message(kafka_message.value())

				logger.info("Получено сообщение из Kafka: %s", payload)

				handle_message(payload)

				consumer.commit(message=kafka_message)

				logger.info("Сообщение обработано, offset закоммичен")

			except Exception:
				logger.exception("Ошибка обработки Kafka-сообщения")

				# Для учебного проекта можно закоммитить, чтобы consumer не завис на одном битом сообщении.
				# Для более правильной архитектуры потом лучше сделать retry или dead letter topic.
				consumer.commit(message=kafka_message)

	except KeyboardInterrupt:
		logger.info("Остановка consumer")

	finally:
		consumer.close()
		logger.info("Consumer остановлен")


if __name__ == "__main__":
	main()