"""Document processing service delegating to specialized input handlers."""

import os
from typing import Dict, Any, Union, Optional
from pathlib import Path

from backend.app.input_handlers.text_handler import TextHandler
from backend.app.input_handlers.pdf_handler import PDFHandler
from backend.app.input_handlers.docx_handler import DocxHandler
from backend.app.input_handlers.image_handler import ImageHandler
from backend.app.input_handlers.audio_handler import AudioHandler
from backend.app.input_handlers.article_handler import ArticleHandler
from backend.app.core.logging import logger


class DocumentService:
    """Unified service to convert any supported multi-input format into normalized text."""

    def __init__(self):
        self.text_handler = TextHandler()
        self.pdf_handler = PDFHandler()
        self.docx_handler = DocxHandler()
        self.image_handler = ImageHandler()
        self.audio_handler = AudioHandler()
        self.article_handler = ArticleHandler()

    def process_text_input(self, text: str) -> Dict[str, Any]:
        """Processes raw text input."""
        res = self.text_handler.extract_text(text)
        res["input_type"] = "text"
        res["source_name"] = "Direct Input"
        return res

    def process_url_input(self, url: str) -> Dict[str, Any]:
        """Scrapes and parses article from URL."""
        res = self.article_handler.extract_text(url)
        res["input_type"] = "url"
        res["source_name"] = res.get("metadata", {}).get("title") or url
        return res

    def process_file_input(
        self,
        file_bytes: bytes,
        filename: str,
        content_type: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Detects file type from extension and extracts text through the corresponding handler.
        """
        ext = Path(filename).suffix.lower()
        logger.info(f"Processing uploaded file: '{filename}' (extension: '{ext}', size: {len(file_bytes)} bytes)")

        # 1. PDF
        if ext == ".pdf":
            res = self.pdf_handler.extract_text(file_bytes, **kwargs)
            res["input_type"] = "pdf"
            res["source_name"] = filename
            return res

        # 2. Word Document
        elif ext in (".docx", ".doc"):
            res = self.docx_handler.extract_text(file_bytes, **kwargs)
            res["input_type"] = "docx"
            res["source_name"] = filename
            return res

        # 3. Images (OCR)
        elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"):
            preprocess_mode = kwargs.get("preprocess_mode", "standard")
            res = self.image_handler.extract_text(file_bytes, preprocess_mode=preprocess_mode)
            res["input_type"] = "image"
            res["source_name"] = filename
            return res

        # 4. Audio (STT)
        elif ext in (".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac"):
            res = self.audio_handler.extract_text(file_bytes, filename=filename)
            res["input_type"] = "audio"
            res["source_name"] = filename
            return res

        # 5. Plain text file
        elif ext in (".txt", ".md", ".csv", ".json", ".log"):
            try:
                text_content = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                text_content = file_bytes.decode("latin-1", errors="ignore")
            res = self.text_handler.extract_text(text_content)
            res["input_type"] = "text"
            res["source_name"] = filename
            return res

        else:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "input_type": "unknown",
                "source_name": filename,
                "success": False,
                "error_message": f"Unsupported file extension '{ext}'. Allowed types: PDF, DOCX, TXT, Images, Audio.",
            }
