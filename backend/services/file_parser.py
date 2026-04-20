import os
from pathlib import Path
from typing import Optional, List
from abc import ABC, abstractmethod

import pypdf
import docx
import markdown
import aiofiles


class BaseParser(ABC):
    """Base class for file parsers"""

    @abstractmethod
    async def parse(self, file_path: str) -> str:
        """Parse file and return text content"""
        pass

    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """Return list of supported file extensions"""
        pass


class PDFParser(BaseParser):
    """Parser for PDF files"""

    async def parse(self, file_path: str) -> str:
        text = ""
        async with aiofiles.open(file_path, "rb") as f:
            content = await f.read()

        pdf_reader = pypdf.PdfReader(file_path)
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n\n"
        return text.strip()

    def supported_extensions(self) -> List[str]:
        return [".pdf"]


class TextParser(BaseParser):
    """Parser for plain text files"""

    async def parse(self, file_path: str) -> str:
        async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
            return await f.read()

    def supported_extensions(self) -> List[str]:
        return [".txt"]


class MarkdownParser(BaseParser):
    """Parser for Markdown files"""

    async def parse(self, file_path: str) -> str:
        async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
            content = await f.read()
        # Convert to HTML then strip tags for plain text
        html = markdown.markdown(content)
        # Simple HTML tag stripping
        import re
        text = re.sub(r"<[^>]+>", "", html)
        return text

    def supported_extensions(self) -> List[str]:
        return [".md", ".markdown"]


class DocxParser(BaseParser):
    """Parser for Word documents"""

    async def parse(self, file_path: str) -> str:
        doc = docx.Document(file_path)
        text = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)
        return "\n\n".join(text)

    def supported_extensions(self) -> List[str]:
        return [".docx"]


class FileParserService:
    """Service for parsing uploaded files"""

    def __init__(self):
        self.parsers: List[BaseParser] = [
            PDFParser(),
            TextParser(),
            MarkdownParser(),
            DocxParser()
        ]

    def get_parser(self, file_path: str) -> Optional[BaseParser]:
        """Get appropriate parser for file extension"""
        ext = Path(file_path).suffix.lower()
        for parser in self.parsers:
            if ext in parser.supported_extensions():
                return parser
        return None

    def is_supported(self, file_path: str) -> bool:
        """Check if file type is supported"""
        return self.get_parser(file_path) is not None

    def supported_extensions(self) -> List[str]:
        """Get all supported extensions"""
        extensions = []
        for parser in self.parsers:
            extensions.extend(parser.supported_extensions())
        return extensions

    async def parse_file(self, file_path: str) -> str:
        """Parse a file and return its text content"""
        parser = self.get_parser(file_path)
        if not parser:
            raise ValueError(f"Unsupported file type: {Path(file_path).suffix}")
        return await parser.parse(file_path)


# Singleton instance
file_parser_service = FileParserService()
