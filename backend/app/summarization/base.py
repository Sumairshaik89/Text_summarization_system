"""Base abstract interface for all summarization engines."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import math


class BaseSummarizer(ABC):
    """Abstract base class that all summarization engines implement."""

    @abstractmethod
    def summarize(self, text: str, **kwargs) -> Dict[str, Any]:
        """
        Executes summarization on the provided text.

        Returns:
            Dictionary containing at minimum:
            - 'summary': Generated summary text
            - 'method': Name of the method used
            - 'original_word_count': Int
            - 'summary_word_count': Int
            - 'original_sentence_count': Int
            - 'summary_sentence_count': Int
        """
        pass

    @staticmethod
    def calculate_target_sentence_count(
        total_sentences: int,
        length_preset: str = "medium",
        custom_percentage: float = 20.0,
        explicit_target: int = None,
    ) -> int:
        """
        Determines the target number of sentences based on presets or custom ratio.

        Presets:
        - short: ~12-15% (min 1-2 sentences)
        - medium: ~25% (min 2 sentences)
        - long: ~40% (min 3 sentences)
        - custom: custom_percentage%
        """
        if total_sentences <= 1:
            return 1

        if explicit_target and explicit_target > 0:
            return min(explicit_target, total_sentences)

        preset = length_preset.lower()
        if preset == "short":
            ratio = 0.15
            target = max(1, math.ceil(total_sentences * ratio))
        elif preset == "long":
            ratio = 0.40
            target = max(2, math.ceil(total_sentences * ratio))
        elif preset == "custom":
            ratio = max(0.05, min(0.90, custom_percentage / 100.0))
            target = max(1, math.ceil(total_sentences * ratio))
        else:  # medium is default
            ratio = 0.25
            target = max(2, math.ceil(total_sentences * ratio))

        # Ensure target doesn't exceed total sentences
        return min(target, total_sentences)
