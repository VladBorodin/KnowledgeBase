from pathlib import Path
from docling.document_converter import DocumentConverter
from markitdown import MarkItDown

# Класс сервиса для преобразования в Markdown

class MarkdownConverterService:
	# Преобразование документа в Markdown
	def convert_to_markdown(self, file_path: str) -> str:
		project_root_path = Path(__file__).resolve().parents[2]
		normalized_file_path = Path(file_path.replace("\\", "/"))

		if normalized_file_path.is_absolute():
			file = normalized_file_path
		else:
			file = project_root_path / normalized_file_path

		if not file.exists():
			raise FileNotFoundError(f"Файл не найден: {file.resolve()}")

		try:
			return self._convert_with_docling(file)
		except Exception as docling_exception:
			try:
				return self._convert_with_markitdown(file)
			except Exception as markitdown_exception:
				raise RuntimeError(
					"Не удалось конвертировать документ в Markdown. "
					f"Docling error: {docling_exception}. "
					f"MarkItDown error: {markitdown_exception}."
				)

	# Конвертаци в Markdown при помощи DocLing
	def _convert_with_docling(self, file: Path) -> str:

		converter = DocumentConverter()
		result = converter.convert(str(file))

		markdown = result.document.export_to_markdown()

		return self._normalize_markdown(markdown)

	# Приватный метод - Конвертация в Markdown при помощи MarkItDown
	def _convert_with_markitdown(self, file: Path) -> str:

		converter = MarkItDown()
		result = converter.convert(str(file))

		return self._normalize_markdown(result.text_content)

	# Приватный метод - нормализаци Markdown
	def _normalize_markdown(self, markdown: str) -> str:
		lines = markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")

		normalized_lines = []
		empty_line_count = 0

		for line in lines:
			stripped_line = line.rstrip()

			if not stripped_line:
				empty_line_count += 1

				if empty_line_count <= 2:
					normalized_lines.append("")

				continue

			empty_line_count = 0
			normalized_lines.append(stripped_line)

		return "\n".join(normalized_lines).strip()