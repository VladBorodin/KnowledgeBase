from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate, KnowledgeBaseResponse
from app.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter()


@router.get("/", response_model=List[KnowledgeBaseResponse])
def get_knowledge_bases(
	db: Session = Depends(get_db),
	skip: int = Query(0, ge=0, description="Количество пропускаемых элементов"),
	limit: int = Query(20, ge=1, le=20, description="Максимальное количество элементов (не более 20)")
):
	"""
	Получить список элементов базы знаний с пагинацией.
	"""
	return KnowledgeBaseService.get_list(db, skip=skip, limit=limit)


@router.get("/{item_id}", response_model=KnowledgeBaseResponse)
def get_knowledge_base(item_id: int, db: Session = Depends(get_db)):
	item = KnowledgeBaseService.get_by_id(db, item_id)
	if not item:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Элемент базы знаний не найден"
		)
	return item


@router.post("/create", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
def create_knowledge_base(data: KnowledgeBaseCreate, db: Session = Depends(get_db)):
	"""
	Создать новый элемент базы знаний.
	"""
	try:
		return KnowledgeBaseService.create_knowledge_base(db, data)
	except ValueError as error:
		if str(error) == "category_not_found":
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail="Категория не найдена"
			)
		if str(error) == "created_by_user_not_found":
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail="Пользователь-автор не найден"
			)
		raise


@router.put("/update/{item_id}", response_model=KnowledgeBaseResponse)
def update_knowledge_base(item_id: int, data: KnowledgeBaseUpdate, db: Session = Depends(get_db)):
	"""
	Обновить элемент базы знаний.
	"""
	item = KnowledgeBaseService.get_by_id(db, item_id)
	if not item:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Элемент базы знаний не найден"
		)

	try:
		return KnowledgeBaseService.update_knowledge_base(db, item, data)
	except ValueError as error:
		if str(error) == "category_not_found":
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail="Категория не найдена"
			)
		if str(error) == "created_by_user_not_found":
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail="Пользователь-автор не найден"
			)
		raise


@router.delete("/delete/{item_id}")
def delete_knowledge_base(item_id: int, db: Session = Depends(get_db)):
	"""
	Удалить элемент базы знаний.
	"""
	item = KnowledgeBaseService.get_by_id(db, item_id)
	if not item:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Элемент базы знаний не найден"
		)

	KnowledgeBaseService.delete_knowledge_base(db, item)
	return {"ok": True}