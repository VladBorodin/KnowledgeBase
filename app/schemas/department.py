from pydantic import BaseModel
from typing import Optional


class DepartmentBase(BaseModel):
	title: str


class DepartmentCreate(DepartmentBase):
	pass


class DepartmentUpdate(BaseModel):
	title: Optional[str] = None


class DepartmentResponse(DepartmentBase):
	id: int
	created_at: int
	updated_at: Optional[int] = None

	class Config:
		from_attributes = True