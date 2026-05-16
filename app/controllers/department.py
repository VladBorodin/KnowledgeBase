from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.department import DepartmentCreate
from app.services.department_service import DepartmentService

router = APIRouter()

@router.get("/")
def get_list(*, db: Session = Depends(get_db), offset: int = 0, limit: int = 50):
    return DepartmentService.get_list(db, offset, limit)

@router.get("/{id}")
def get_by_id(*, db: Session = Depends(get_db), id: int):
    return DepartmentService.get_by_id(db, id)

@router.post("/create")
def create_department(*, db: Session = Depends(get_db), dep: DepartmentCreate):
    dep = DepartmentService.create_department(db, dep)
    return dep

@router.delete("/delete/{id}")
def delete_department(*, db: Session = Depends(get_db)):
    pass

@router.put("/update/{id}")
def update_departmen(*, db: Session = Depends(get_db)):
    pass