from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pathlib import Path
import uuid
import shutil

from confluent_kafka import Producer

from app.db.session import get_db
from app.services.document_service import DocumentService

router = APIRouter()

UPLOAD_DIR = "uploaded_files"


@router.post("/upload")
def upload(*, db: Session = Depends(get_db), department_id: int, title: str, file: UploadFile = File(...)):
    '''
    Загрузка файлов документов на сервер
    '''
    upload_path = Path(UPLOAD_DIR)
    upload_path.mkdir(parents=True, exist_ok=True)

    file_extention = Path(file.filename).suffix if file.filename else ''
    unique_id = uuid.uuid4()
    unique_filename = f"{unique_id}{file_extention}"    

    file_path = upload_path / unique_filename

    try:
        with open(file_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_size = file_path.stat().st_size
        
        doc = {
            "title": title,
            "document_type": file_extention,
            "document_uuid": str(unique_id),
            "document_size": file_size,
            "document_filename": file.filename,
            "document_filepath": str(file_path),
            "author_id": 1,
            "department_id": department_id,
            "status_id": 1
        }
        # Запись документа к БД
        document = DocumentService.create_document(db, doc)

        # Поставить в очеред на обработку (продюсер) в kafka
        conf = {'bootstrap.servers':'localhost:9092'}
        producer = Producer(conf)
        producer.produce('documents', key=str(unique_id), value=str(file_path))
        producer.flush()

        # Если успешно, то нужно обработать документ
        '''
        if document:
            # Разбить на смысловые блоки
            chunks = ChunkService.split_document_llm(document)
        
            # Блоки записать в базу знаний (БД)
            for chunk in chunks:
                result = KnowledgeBaseService.create_knowledge_base(db, chunk)
        else:
            pass
        '''
        

    except Exception as e:
        raise HTTPException(
            status_code=500,
			detail=f"Ошибка сохранения файла {str(e)}"
        )
    finally:
        file.file.close()

    return {
        "message": "Файл успешно загружен",
        "filename": unique_filename,
        "original_file": file.filename,
        "document_id": unique_id,
        "path": str(file_path)
    }


@router.get("/docs")
def get_list_docs(*, db: Session = Depends(get_db)):
    # Список документов со статусами
    pass

@router.get("/doc/{id}")
def get_document_status(*, db: Session = Depends(get_db), id: str):
    # Узнать статус загруженного документа
    pass