from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.services.chat_service import ChatService
from app.db.session import get_db
from app.schemas.chat import ChatCreate, ChatResponse, ChatEnter

from typing import List

router = APIRouter()

@router.get("/", response_model=List[ChatResponse])
def list_chats(*, db: Session = Depends(get_db), skip: int = 0, limit: int = 50):
    chats = ChatService.get_chats(db, skip=skip, limit=limit)
    return chats

@router.post("/")
def create_chat(*, db: Session = Depends(get_db), chat_in: ChatCreate):
    chat = ChatService.create_direct_chat(db, chat_in)
    return chat

# Вступление пользователя в чат
@router.post("/enter")
def enter_user_to_chat(*, db: Session = Depends(get_db), enter_user: ChatEnter):
    isEnter = ChatService.enter_user_chat(db, enter_user)
    if isEnter:
        raise HTTPException(
            status_code=status.HTTP_200_OK,
            detail="Вы успешно вступили"
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Чат не найден"
        )
