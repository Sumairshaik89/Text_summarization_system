"""Text cleaning and normalization module for NLP preprocessing."""

import re
import unicodedata
from typing import Dict

# Common English contraction mappings
CONTRACTIONS_DICT: Dict[str, str] = {
    "ain't": "is not",
    "aren't": "are not",
    "can't": "cannot",
    "can't've": "cannot have",
    "'cause": "because",
    "could've": "could have",
    "couldn't": "could not",
    "didn't": "did not",
    "doesn't": "does not",
    "don't": "do not",
    "hadn't": "had not",
    "hasn't": "has not",
    "haven't": "have not",
    "he'd": "he would",
    "he'll": "he will",
    "he's": "he is",
    "how'd": "how did",
    "how'll": "how will",
    "how's": "how is",
    "i'd": "i would",
    "i'll": "i will",
    "i'm": "i am",
    "i've": "i have",
    "isn't": "is not",
    "it'd": "it would",
    "it'll": "it will",
    "it's": "it is",
    "let's": "let us",
    "mustn't": "must not",
    "shan't": "shall not",
    "she'd": "she would",
    "she'll": "she will",
    "she's": "she is",
    "should've": "should have",
    "shouldn't": "should not",
    "that's": "that is",
    "there's": "there is",
    "they'd": "they would",
    "they'll": "they will",
    "they're": "they are",
    "they've": "they have",
    "wasn't": "was not",
    "we'd": "we would",
    "we'll": "we will",
    "we're": "we are",
    "we've": "we have",
    "weren't": "were not",
    "what'll": "what will",
    "what're": "what are",
    "what's": "what is",
    "what've": "what have",
    "where's": "where is",
    "who'll": "who will",
    "who's": "who is",
    "won't": "will not",
    "wouldn't": "would not",
    "you'd": "you would",
    "you'll": "you will",
    "you're": "you are",
    "you've": "you have",
}


def expand_contractions(text: str) -> str:
    """Expands standard English contractions."""
    pattern = re.compile(r"\b(" + "|".join(re.escape(k) for k in CONTRACTIONS_DICT.keys()) + r")\b", re.IGNORECASE)

    def replace(match):
        matched = match.group(0).lower()
        return CONTRACTIONS_DICT.get(matched, match.group(0))

    return pattern.sub(replace, text)


def normalize_unicode(text: str) -> str:
    """Standardizes unicode characters (quotes, dashes, accents)."""
    # Normalize unicode to NFKC
    normalized = unicodedata.normalize("NFKC", text)
    # Replace smart quotes and dashes with standard ASCII
    replacements = {
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2014": " - ",
        "\u2013": " - ",
        "\u2026": "...",
        "\u00a0": " ",  # Non-breaking space
    }
    for orig, rep in replacements.items():
        normalized = normalized.replace(orig, rep)
    return normalized


def clean_text(
    text: str,
    expand_contr: bool = True,
    remove_urls: bool = True,
    remove_special_chars: bool = False,
    normalize_spaces: bool = True,
) -> str:
    """
    Cleans and standardizes raw text without destroying sentence boundaries.
    
    Args:
        text: Raw input string.
        expand_contr: Whether to expand contractions (e.g. don't -> do not).
        remove_urls: Whether to strip web hyperlinks.
        remove_special_chars: Whether to strip symbols (default False to preserve punctuation).
        normalize_spaces: Whether to collapse multiple whitespaces.
        
    Returns:
        Cleaned text string.
    """
    if not text:
        return ""

    cleaned = normalize_unicode(text)

    if remove_urls:
        cleaned = re.sub(r"https?://\S+|www\.\S+", "", cleaned)
        cleaned = re.sub(r"\S+@\S+", "", cleaned)

    if expand_contr:
        cleaned = expand_contractions(cleaned)

    if remove_special_chars:
        # Keep alphanumeric, basic punctuation (. , ! ? ' " -)
        cleaned = re.sub(r"[^\w\s.,!?'\"-]", " ", cleaned)

    if normalize_spaces:
        # Collapse multiple spaces and tabs, preserving paragraph breaks
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        cleaned = re.sub(r"\n\s*\n+", "\n\n", cleaned)
        cleaned = cleaned.strip()

    return cleaned
