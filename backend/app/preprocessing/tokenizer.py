"""Word tokenization module using NLTK and regex fallback."""

import re
from typing import List


def regex_word_tokenize(text: str) -> List[str]:
    """Fallback word tokenizer using regular expression pattern matching."""
    # Matches words, hyphenated compounds, or individual punctuation marks
    pattern = r"\b[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*\b|[.,!?;:\"()\[\]{}]"
    return re.findall(pattern, text)


def tokenize_words(text: str, lower: bool = False, remove_punctuation: bool = False) -> List[str]:
    """
    Tokenizes input text into a list of word/symbol tokens.

    Args:
        text: Input string or sentence.
        lower: Whether to lowercase all tokens.
        remove_punctuation: Whether to exclude punctuation-only tokens.

    Returns:
        List of string tokens.
    """
    if not text:
        return []

    tokens: List[str] = []
    try:
        import nltk
        tokens = nltk.word_tokenize(text)
    except Exception:
        tokens = regex_word_tokenize(text)

    if not tokens:
        tokens = regex_word_tokenize(text)

    if lower:
        tokens = [t.lower() for t in tokens]

    if remove_punctuation:
        tokens = [t for t in tokens if any(c.isalnum() for c in t)]

    return tokens
