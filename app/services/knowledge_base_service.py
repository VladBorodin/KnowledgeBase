import time
from sqlalchemy.orm import Session
from app.models.knowledge_base import KnowledgeBase

class KnowledgeBaseService:

    @staticmethod
    def get_list(db: Session, skip: int = 0, limit: int = 20):
        # Получение списка с пагинацией. 
        # Лимит по умолчанию 20, сортировка по id descending (сначала новые)
        return db.query(KnowledgeBase).order_by(KnowledgeBase.id.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, item_id: int):
        return db.query(KnowledgeBase).filter(KnowledgeBase.id == item_id).first()

    @staticmethod
    def create_knowledge_base(db: Session, data):
        # created_at заполнится автоматически из default в модели
        item = KnowledgeBase(
            title=data.title,
            content=data.content,
            category_id=data.category_id
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_knowledge_base(db: Session, item: KnowledgeBase, data):
        if data.title is not None:
            item.title = data.title
        
        if data.content is not None:
            item.content = data.content
            
        if data.category_id is not None:
            item.category_id = data.category_id

        # Обновляем время изменения
        item.updated_at = int(time.time())

        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_knowledge_base(db: Session, item: KnowledgeBase):
        db.delete(item)
        db.commit()