"""Base abstract interface for multi-format input handlers."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pathlib import Path


class BaseInputHandler(ABC):
    """Abstract base class for all input extractors."""

    @abstractmethod
    def extract_text(self, source: Any, **kwargs) -> Dict[str, Any]:
        """
        Extracts and normalizes text from the given source (file path, bytes, or string).

        Returns:
            Dictionary containing at minimum:
            - 'text': Extracted plain text string
            - 'word_count': Total word count
            - 'sentence_count': Total sentence count
            - 'metadata': Handler-specific metadata dict
            - 'success': Boolean
            - 'error_message': Optional error string if failed
        """
        pass

    @staticmethod
    def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
        """Checks if the file has an allowed extension."""
        ext = Path(filename).suffix.lower()
        return ext in allowed_extensions
