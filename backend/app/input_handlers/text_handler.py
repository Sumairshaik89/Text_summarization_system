"""Plain text input handler."""

from typing import Dict, Any
from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text


class TextHandler(BaseInputHandler):
    """Processes plain text input."""

    def extract_text(self, source: str, **kwargs) -> Dict[str, Any]:
        """
        Validates and standardizes direct plain text input.
        """
        if not source or not source.strip():
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": "Input text is empty.",
            }

        cleaned = clean_text(source)
        words = cleaned.split()
        sentences = segment_sentences(cleaned)

        return {
            "text": cleaned,
            "word_count": len(words),
            "sentence_count": len(sentences),
            "metadata": {"char_count": len(cleaned)},
            "success": True,
            "error_message": None,
        }
