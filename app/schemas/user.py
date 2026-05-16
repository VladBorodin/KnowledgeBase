from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
	email: EmailStr
	username: str

class UserCreate(UserBase):
	password: str

class UserResponse(UserBase):
	id: int
	created_at: int

	class Config:
		from_attributes = True

class UserUpdate(BaseModel):
	email: Optional[EmailStr] = None
	username: Optional[str] = None
	password: Optional[str] = None
	department_id: Optional[int] = None
	position_id: Optional[int] = None

class UserLogin(BaseModel):
	email: EmailStr
	password: str