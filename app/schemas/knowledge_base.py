from pydantic import BaseModel
from typing import Optional

class KnowledgeBaseBase(BaseModel):
    title: str
    content: str
    category_id: int

class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass

class KnowledgeBaseUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category_id: Optional[int] = None

class KnowledgeBaseResponse(KnowledgeBaseBase):
    id: int
    created_at: int
    updated_at: Optional[int] = None

    class Config:
        from_attributes = True