from fastapi import APIRouter, Depends
from typing import List
from sqlalchemy.orm import Session

from app.services.message_service import MessageService
from app.models.message import Message
from app.db.session import get_db
from app.schemas.message import MessageCreate

router = APIRouter()

@router.get("/")
def get_messages(*, db: Session = Depends(get_db), skip: int = 0, limit: int = 50):
    return MessageService.get_messages(db, skip, limit)

@router.get("/user/{user_id}")
def get_message_by_user(*, db: Session = Depends(get_db), user_id: int, skip: int = 0, limit: int = 50):
    return MessageService.get_message_by_user(db, user_id, skip, limit)

# TODO: исправить метод, убрать параметр from_user_id, брать его из авторизации
# TODO: переделать принимаемы параметры в MessageCreate (schemas)
@router.post("/create")
def send_message_to_user(*, db: Session = Depends(get_db), message_in: MessageCreate):
    return MessageService.set_message_to_user(db, message_in)

# TODO: создать метод для удаления сообщения
