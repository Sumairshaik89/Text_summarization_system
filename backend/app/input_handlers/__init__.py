"""Input handlers package."""
from backend.app.input_handlers.base import BaseInputHandler
from backend.app.input_handlers.text_handler import TextHandler
from backend.app.input_handlers.pdf_handler import PDFHandler
from backend.app.input_handlers.docx_handler import DocxHandler
from backend.app.input_handlers.image_handler import ImageHandler
from backend.app.input_handlers.audio_handler import AudioHandler
from backend.app.input_handlers.article_handler import ArticleHandler

__all__ = [
    "BaseInputHandler",
    "TextHandler",
    "PDFHandler",
    "DocxHandler",
    "ImageHandler",
    "AudioHandler",
    "ArticleHandler",
]
