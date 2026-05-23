from document_parser import DocumentParser

class XlsxParser(DocumentParser):
    def parse_document(self, content: bytes) -> list[str]:
        # Разбор документа XLSX на чанки
        pass