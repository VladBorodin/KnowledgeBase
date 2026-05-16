from pydantic import BaseModel
from typing import Optional


class CategoryBase(BaseModel):
    title: str
    department_id: int

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    title: Optional[str] = None
    department_id: Optional[int] = None

class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True