import time

from sqlalchemy.orm import Session

from app.models.department import Department
from app.models.document import Document

def now_epoch() -> int:
    return int(time.time())

class DocumentService:

    @staticmethod
    def create_document(db: Session, data):
        department = db.query(Department).filter(Department.id == data["department_id"]).first()
        if not department:
            raise ValueError("department_not_found")

        document = Document(
            document_title = data["title"],
            document_uuid = data["document_uuid"],
            document_type = data["document_type"],
            document_size = data["document_size"],
            document_filename = data["document_filename"],
            document_file_path = data["document_filepath"],
            document_status_id = data["status_id"],
            author_id = data["author_id"],
            document_department_id = data["department_id"]
        )

        db.add(document)
        db.commit()
        db.refresh(document)
        return document