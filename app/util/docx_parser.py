from document_parser import DocumentParser

class DocxParser(DocumentParser):    
    def parse_document(self, content: bytes) -> list[str]:
        # Разбор документа DOCX на чанки
        pass