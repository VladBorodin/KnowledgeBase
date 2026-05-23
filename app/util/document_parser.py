from abc import ABC, abstractmethod

class DocumentParser(ABC):
    @abstractmethod
    def parse_document(self, content: bytes) -> list[str]:
        pass