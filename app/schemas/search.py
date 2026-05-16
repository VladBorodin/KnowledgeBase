from pydantic import BaseModel
from typing import Optional

class SearchResponse(BaseModel):
    id: int
    title: str
    content: str
    categody: str