import time

from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.department import Department

def now_epoch() -> int:
	return int(time.time())

class ChunkService:

    # Разбиение документа на чанки (смысловые блоки) при помощи LLM
    @staticmethod
    def split_document_llm(document):
        # Настройки подключения к LLM

        # Системный промпт        

        # Текст документа - извлечь текст из файла
        '''
        Формат - Парсер
            .pdf - pypdf, PyMuPDF, pdfplumber
            .docx - python-docx, docx2txt
            .xlsx - openpyxl, pandas
            .pptx - python-pptx
            .html - BeautifulSoup
            .rtf - striprtf
            .odt - odfpy
        '''
        match document.type:
            case '.pdf':
                pass
            case '.docx':
                pass
            case '.rtf':
                pass
        
        


        # Формируем запрос и отправляем

    # Разбиение документа на чанки (смысловые блоки) при помощи библиотек
    @staticmethod
    def split_document(document):
        pass