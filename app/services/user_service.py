from sqlalchemy.orm import Session

from app.models.user import User
from app.models.department import Department
from app.models.position import Position
from app.schemas.user import UserCreate, UserUpdate, UserLogin
from app.core.security import hash_password, verify_password


class UserService:
	@staticmethod
	def get_user(db: Session, user_id: int):
		return db.query(User).filter(User.id == user_id).first()

	@staticmethod
	def get_users(db: Session, skip: int = 0, limit: int = 50):
		return db.query(User).offset(skip).limit(limit).all()

	@staticmethod
	def get_by_email(db: Session, email: str) -> User | None:
		return db.query(User).filter(User.email == email).first()

	@staticmethod
	def get_by_username(db: Session, username: str) -> User | None:
		return db.query(User).filter(User.username == username).first()

	#изменен - проверка существует ли почта и ник - заранее
	#проверка отдела
	@staticmethod
	def create_user(db: Session, user_create: UserCreate) -> User:
		existing_email = UserService.get_by_email(db, user_create.email)
		if existing_email:
			raise ValueError("email_exists")

		existing_username = UserService.get_by_username(db, user_create.username)
		if existing_username:
			raise ValueError("username_exists")

		UserService._validate_department_and_position(
			db,
			user_create.department_id,
			user_create.position_id
		)

		user = User(
			email=user_create.email,
			username=user_create.username,
			hash_password=hash_password(user_create.password),
			department_id=user_create.department_id,
			position_id=user_create.position_id
		)
		db.add(user)
		db.commit()
		db.refresh(user)
		return user
	
	@staticmethod
	def delete_user(db: Session, user_id: int):
		db_user = db.query(User).filter(User.id == user_id).first()
		if not db_user:
			return False
		
		db.delete(db_user)
		db.commit()
		return True
	
	@staticmethod
	def update_user(db: Session, user_id: int, user_update: UserUpdate):
		db_user = db.query(User).filter(User.id == user_id).first()
		if not db_user:
			return None
		
		if user_update.email is not None:
			existing_email = UserService.get_by_email(db, user_update.email)
			if existing_email and existing_email.id != user_id:
				raise ValueError("email_exists")
			db_user.email = user_update.email
		
		if user_update.username is not None:
			existing_username = UserService.get_by_username(db, user_update.username)
			if existing_username and existing_username.id != user_id:
				raise ValueError("username_exists")
			db_user.username = user_update.username
		
		new_department_id = db_user.department_id
		new_position_id = db_user.position_id

		if user_update.department_id is not None:
			new_department_id = user_update.department_id

		if user_update.position_id is not None:
			new_position_id = user_update.position_id

		UserService._validate_department_and_position(
			db,
			new_department_id,
			new_position_id
		)

		if user_update.department_id is not None:
			db_user.department_id = user_update.department_id

		if user_update.position_id is not None:
			db_user.position_id = user_update.position_id

		if user_update.password is not None:
			db_user.hash_password = hash_password(user_update.password)

		db.commit()
		db.refresh(db_user)
		return db_user
	
	@staticmethod
	def login_user(db: Session, user_login: UserLogin):
		user = UserService.get_by_email(db, user_login.email)
		if not user:
			return False

		return verify_password(user_login.password, user.hash_password)
	
	@staticmethod
	def authenticate(db: Session, user_login: UserLogin) -> User | None:
		user = UserService.get_by_email(db, user_login.email)
		if not user:
			return None

		if not verify_password(user_login.password, user.hash_password):
			return None

		return user

	@staticmethod
	def _validate_department_and_position(
		db: Session,
		department_id: int | None,
		position_id: int | None
	):
		department = None
		position = None

		if department_id is not None:
			department = db.query(Department).filter(Department.id == department_id).first()
			if not department:
				raise ValueError("department_not_found")

		if position_id is not None:
			position = db.query(Position).filter(Position.id == position_id).first()
			if not position:
				raise ValueError("position_not_found")

		if department_id is not None and position_id is not None:
			if position.department_id != department_id:
				raise ValueError("position_department_mismatch")

		return department, position