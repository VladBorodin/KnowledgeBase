from pydantic import BaseModel
from typing import Optional


class PositionBase(BaseModel):
	title: str
	department_id: int

class PositionCreate(PositionBase):
	pass

class PositionUpdate(BaseModel):
	title: Optional[str] = None
	department_id: Optional[int] = None

class PositionResponse(PositionBase):
	id: int
	created_at: int
	updated_at: Optional[int] = None

	class Config:
		from_attributes = True