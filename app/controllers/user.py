from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.services.user_service import UserService
from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate

from typing import List

router = APIRouter()

@router.get("/", response_model=List[UserResponse])
def list_users(*, db: Session = Depends(get_db), skip: int = 0, limit: int = 50):
    users = UserService.get_users(db, skip=skip, limit=limit)
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user(*, db: Session = Depends(get_db), user_id: int):
    user = UserService.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user

@router.post("/")
def create_user(*, db: Session = Depends(get_db), user_in: UserCreate):
    user = UserService.create_user(db, user_in)
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(*, db: Session = Depends(get_db), user_id: int, user_up: UserUpdate):
    user = UserService.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    updated_user = UserService.update_user(db, user_id=user_id, user_update=user_up)
    return updated_user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(*, db: Session = Depends(get_db), user_id: int):
    user = UserService.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    UserService.delete_user(db, user_id=user_id)
    return None