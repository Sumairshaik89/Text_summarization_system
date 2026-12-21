"""Automated tests for Multi-Format Input Handlers."""

import io
import pytest
from backend.app.input_handlers.text_handler import TextHandler
from backend.app.input_handlers.pdf_handler import PDFHandler
from backend.app.input_handlers.docx_handler import DocxHandler
from backend.app.input_handlers.article_handler import ArticleHandler
from backend.app.input_handlers.image_handler import ImageHandler
from backend.app.input_handlers.audio_handler import AudioHandler


def test_text_handler_valid():
    handler = TextHandler()
    res = handler.extract_text("Natural Language Processing allows computers to extract meaning from text.")
    assert res["success"] is True
    assert res["word_count"] > 5
    assert res["sentence_count"] == 1


def test_text_handler_empty():
    handler = TextHandler()
    res = handler.extract_text("")
    assert res["success"] is False
    assert "empty" in res["error_message"].lower()


def test_article_handler_invalid_url():
    handler = ArticleHandler()
    res = handler.extract_text("not_a_valid_url")
    assert res["success"] is False
    assert "invalid url" in res["error_message"].lower()


def test_docx_handler_in_memory():
    handler = DocxHandler()
    try:
        import docx
        doc = docx.Document()
        doc.add_heading("Quantum Computing Advances", level=1)
        doc.add_paragraph("Quantum computers leverage qubits and superposition to solve complex problems.")
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        
        res = handler.extract_text(buf.getvalue())
        assert res["success"] is True
        assert "Quantum computers leverage" in res["text"]
        assert res["word_count"] > 5
    except ImportError:
        pytest.skip("python-docx not installed yet.")


def test_pdf_handler_in_memory():
    handler = PDFHandler()
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=letter)
        styles = getSampleStyleSheet()
        story = [Paragraph("Artificial intelligence transforms modern science and discovery.", styles["Normal"])]
        doc.build(story)
        buf.seek(0)
        
        res = handler.extract_text(buf.getvalue())
        assert res["success"] is True
        assert "Artificial intelligence" in res["text"]
    except ImportError:
        pytest.skip("PyMuPDF or reportlab not available.")
