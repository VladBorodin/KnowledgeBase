from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.search import SearchResponse
from app.services.search_service import SearchService

from typing import List

router = APIRouter()

@router.post("/")
def search(*, db: Session = Depends(get_db), search_str: str):
    result = SearchService.search(db, search_str)
    return result

@router.post("/assisent")
def search_ai(*, db: Session = Depends(get_db), search_str: str):
    result = SearchService.search_with_ai(db, search_str)
    return result