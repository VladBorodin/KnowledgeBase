import time

from sqlalchemy.orm import Session

from app.models.department import Department
from app.schemas.department import DepartmentCreate, DepartmentUpdate


def now_epoch() -> int:
	return int(time.time())


class DepartmentService:

	@staticmethod
	def get_list(db: Session, skip: int = 0, limit: int = 50):
		departments = db.query(Department).offset(skip).limit(limit).all()
		return departments

	@staticmethod
	def get_by_id(db: Session, dep_id: int):
		department = db.query(Department).filter(Department.id == dep_id).first()
		return department

	@staticmethod
	def create_department(db: Session, dep: DepartmentCreate):
		department = Department(
			title=dep.title
		)
		db.add(department)
		db.commit()
		db.refresh(department)
		return department

	@staticmethod
	def update_department(db: Session, dep_id: int, dep_data: DepartmentUpdate):
		department = db.query(Department).filter(Department.id == dep_id).first()
		if not department:
			return None

		update_data = dep_data.model_dump(exclude_unset=True)

		if "title" in update_data:
			department.title = update_data["title"]

		department.updated_at = now_epoch()

		db.commit()
		db.refresh(department)
		return department

	@staticmethod
	def delete_department(db: Session, dep_id: int):
		department = db.query(Department).filter(Department.id == dep_id).first()
		if not department:
			return False

		db.delete(department)
		db.commit()
		return True