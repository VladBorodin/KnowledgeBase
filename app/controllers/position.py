from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.position import PositionCreate, PositionUpdate, PositionResponse
from app.services.position_service import PositionService

router = APIRouter()


@router.get("/", response_model=List[PositionResponse])
def get_positions(*, db: Session = Depends(get_db), skip: int = 0, limit: int = 50):
	positions = PositionService.get_list(db, skip=skip, limit=limit)
	return positions

@router.get("/{position_id}", response_model=PositionResponse)
def get_position(*, db: Session = Depends(get_db), position_id: int):
	position = PositionService.get_by_id(db, position_id)
	if not position:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Должность не найдена"
		)
	return position

@router.post("/create", response_model=PositionResponse, status_code=status.HTTP_201_CREATED)
def create_position(*, db: Session = Depends(get_db), data: PositionCreate):
	position = PositionService.create_position(db, data)
	return position

@router.put("/update/{position_id}", response_model=PositionResponse)
def update_position(*, db: Session = Depends(get_db), position_id: int, data: PositionUpdate):
	position = PositionService.get_by_id(db, position_id)
	if not position:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Должность не найдена"
		)

	updated_position = PositionService.update_position(db, position, data)
	return updated_position

@router.delete("/delete/{position_id}")
def delete_position(*, db: Session = Depends(get_db), position_id: int):
	position = PositionService.get_by_id(db, position_id)
	if not position:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Должность не найдена"
		)

	PositionService.delete_position(db, position)
	return {"ok": True}