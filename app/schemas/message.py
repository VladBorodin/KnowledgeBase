from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class MessageBase(BaseModel):
    text_message: str

class MessageCreate(MessageBase):
    from_user_id: int
    to_chat_id: int