import time

from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.department import Department

def now_epoch() -> int:
	return int(time.time())

class CategoryService:

	@staticmethod
	def get_list(db: Session, skip: int = 0, limit: int = 100):
		return db.query(Category).offset(skip).limit(limit).all()

	@staticmethod
	def get_by_id(db: Session, category_id: int):
		return db.query(Category).filter(Category.id == category_id).first()

	@staticmethod
	def create_category(db: Session, data):
		department = db.query(Department).filter(Department.id == data.department_id).first()
		if not department:
			raise ValueError("department_not_found")

		category = Category(
			title=data.title,
			department_id=data.department_id
		)
		db.add(category)
		db.commit()
		db.refresh(category)
		return category

	@staticmethod
	def update_category(db: Session, category: Category, data):
		if data.department_id is not None:
			department = db.query(Department).filter(Department.id == data.department_id).first()
			if not department:
				raise ValueError("department_not_found")
			category.department_id = data.department_id

		if data.title is not None:
			category.title = data.title

		category.updated_at = now_epoch()

		db.commit()
		db.refresh(category)
		return category

	@staticmethod
	def delete_category(db: Session, category: Category):
		db.delete(category)
		db.commit()