import re
import time
from dataclasses import dataclass

from fastapi import Depends

from sqlalchemy.orm import Session
from app.db.session import get_db

def now_epoch() -> int:
    return int(time.time())


@dataclass
class ChunkData:
    title: str
    chunk_index: int
    content: str
    metadata: dict    

# Класс сервиса для работы с чанками (кусками) 

class ChunkService:
    @staticmethod
    def split_markdown(markdown: str, chunk_size: int = 1500, chunk_overlap: int = 200) -> list[ChunkData]:
        if chunk_size <= 0:
            raise ValueError("chunk_size должен быть больше 0")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap не может быть отрицательным")

        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap должен быть меньше chunk_size")

        sections = ChunkService._split_markdown_by_headers(markdown)

        chunks = []
        chunk_index = 0

        for section in sections:
            section_chunks = ChunkService._split_text_with_overlap(
                text=section["content"],
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )

            for section_chunk in section_chunks:
                chunks.append(
                    ChunkData(
                        title = str(chunk_index),
                        chunk_index=chunk_index,
                        content=section_chunk,
                        metadata={
                            "headers_path": section["headers_path"]
                        }
                    )
                )

                chunk_index += 1

        return chunks

    @staticmethod
    def _split_markdown_by_headers(markdown: str) -> list[dict]:
        lines = markdown.split("\n")

        sections = []
        current_headers = {}
        current_content_lines = []

        for line in lines:
            header_match = re.match(r"^(#{1,6})\s+(.+)$", line)

            if header_match:
                if current_content_lines:
                    sections.append({
                        "headers_path": ChunkService._build_headers_path(current_headers),
                        "content": "\n".join(current_content_lines).strip()
                    })

                    current_content_lines = []

                header_level = len(header_match.group(1))
                header_text = header_match.group(2).strip()

                current_headers[header_level] = header_text

                for level in list(current_headers.keys()):
                    if level > header_level:
                        del current_headers[level]

            current_content_lines.append(line)

        if current_content_lines:
            sections.append({
                "headers_path": ChunkService._build_headers_path(current_headers),
                "content": "\n".join(current_content_lines).strip()
            })

        return [
            section
            for section in sections
            if section["content"]
        ]

    @staticmethod
    def _build_headers_path(headers: dict) -> list[str]:
        return [
            headers[level]
            for level in sorted(headers.keys())
        ]

    @staticmethod
    def _split_text_with_overlap(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
        chunks = []
        start_position = 0
        step = chunk_size - chunk_overlap

        while start_position < len(text):
            end_position = start_position + chunk_size
            chunk = text[start_position:end_position].strip()

            if chunk:
                chunks.append(chunk)

            start_position += step

        return chunks
    
    @staticmethod
    def save_chunks(doc_id: int, category_id: int, chunks: list[ChunkData], db: Session = Depends(get_db)) -> bool:
        '''
        Сохранение кусков (чанков) в БД
        '''

        for chunk in chunks:
            know = KnowledgeBase(
                title = chunk.title,
                content = chunk.content,
                category_id = category_id,
                is_manual = False,
                source_document_id = doc_id,
                # metadata = chunk.metadata # НЕТ в БД. Должность быть либо JSON или PGVECTOR
            )
            db.add(know)           

        db.commit()
        db.refresh()
        return True