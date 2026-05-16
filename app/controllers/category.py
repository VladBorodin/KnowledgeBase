from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services.category_service import CategoryService

router = APIRouter()


@router.get("/", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
	return CategoryService.get_list(db)

@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(*, category_id: int, db: Session = Depends(get_db)):
	category = CategoryService.get_by_id(db, category_id)
	if not category:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Категория не найдена"
		)
	return category

@router.post("/create", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(*, data: CategoryCreate, db: Session = Depends(get_db)):
	return CategoryService.create_category(db, data)

@router.put("/update/{category_id}", response_model=CategoryResponse)
def update_category(*, category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
	category = CategoryService.get_by_id(db, category_id)
	if not category:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Категория не найдена"
		)

	return CategoryService.update_category(db, category, data)

@router.delete("/delete/{category_id}")
def delete_category(*, category_id: int, db: Session = Depends(get_db)):
	category = CategoryService.get_by_id(db, category_id)
	if not category:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Категория не найдена"
		)

	CategoryService.delete_category(db, category)
	return {"ok": True}