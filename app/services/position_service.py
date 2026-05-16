import time

from sqlalchemy.orm import Session

from app.models.position import Position
from app.models.department import Department


def now_epoch() -> int:
	return int(time.time())


class PositionService:

	@staticmethod
	def get_list(db: Session, skip: int = 0, limit: int = 50):
		return db.query(Position).offset(skip).limit(limit).all()

	@staticmethod
	def get_by_id(db: Session, position_id: int):
		return db.query(Position).filter(Position.id == position_id).first()

	@staticmethod
	def create_position(db: Session, data):
		department = db.query(Department).filter(Department.id == data.department_id).first()
		if not department:
			raise ValueError("department_not_found")

		position = Position(
			title=data.title,
			department_id=data.department_id
		)
		db.add(position)
		db.commit()
		db.refresh(position)
		return position

	@staticmethod
	def update_position(db: Session, position: Position, data):
		if data.department_id is not None:
			department = db.query(Department).filter(Department.id == data.department_id).first()
			if not department:
				raise ValueError("department_not_found")
			position.department_id = data.department_id

		if data.title is not None:
			position.title = data.title

		position.updated_at = now_epoch()

		db.commit()
		db.refresh(position)
		return position

	@staticmethod
	def delete_position(db: Session, position: Position):
		db.delete(position)
		db.commit()