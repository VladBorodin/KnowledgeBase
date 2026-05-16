from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class ChatBase(BaseModel):
    title: str

class ChatCreate(ChatBase):
    from_user_id: int
    to_user_id: int
    chat_type: int

class ChatResponse(ChatBase):
    id: int    

class ChatEnter(BaseModel):
    chat_id: int
    user_id: int