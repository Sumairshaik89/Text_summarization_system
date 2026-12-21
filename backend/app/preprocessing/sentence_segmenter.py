"""Sentence segmentation module using NLTK and robust rule-based fallback."""

import re
from typing import List

# List of common abbreviations to prevent incorrect splits
COMMON_ABBREVIATIONS = {
    "dr.", "mr.", "mrs.", "ms.", "prof.", "sr.", "jr.", "vs.", "etc.",
    "e.g.", "i.e.", "u.s.", "u.k.", "u.n.", "jan.", "feb.", "mar.",
    "apr.", "jun.", "jul.", "aug.", "sep.", "sept.", "oct.", "nov.", "dec.",
    "fig.", "vol.", "no.", "al.", "inc.", "ltd.", "co.", "corp."
}


def rule_based_sent_tokenize(text: str) -> List[str]:
    """
    Robust rule-based sentence segmentation that protects decimal points,
    abbreviations, URLs, and quotation marks.
    """
    if not text or not text.strip():
        return []

    # Step 1: Protect decimal numbers (e.g. 3.14 -> 3<DOT>14)
    protected = re.sub(r"(\d)\.(\d)", r"\1<NUM_DOT>\2", text)

    # Step 2: Protect common abbreviations (preserving original case)
    for abbr in COMMON_ABBREVIATIONS:
        pattern = re.compile(r"\b" + re.escape(abbr), re.IGNORECASE)
        protected = pattern.sub(lambda m: m.group(0).replace(".", "<ABBR_DOT>"), protected)

    # Step 3: Split on sentence terminal punctuation followed by space or newline and uppercase letter or quote
    sentence_split_pattern = r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])"
    raw_sentences = re.split(sentence_split_pattern, protected)

    # Step 4: Restore protected tokens and clean up
    cleaned_sentences: List[str] = []
    for sent in raw_sentences:
        sent = sent.replace("<NUM_DOT>", ".").replace("<ABBR_DOT>", ".")
        sent = sent.strip()
        # Only keep non-empty sentences with at least one alphanumeric character
        if sent and any(c.isalnum() for c in sent):
            cleaned_sentences.append(sent)

    return cleaned_sentences


def segment_sentences(text: str) -> List[str]:
    """
    Splits text into a list of natural sentences.
    Attempts NLTK sent_tokenize first; gracefully falls back to rule_based_sent_tokenize.
    """
    if not text or not text.strip():
        return []

    try:
        import nltk
        sentences = nltk.sent_tokenize(text)
        cleaned = [s.strip() for s in sentences if s.strip() and any(c.isalnum() for c in s)]
        if cleaned:
            return cleaned
    except Exception:
        pass

    return rule_based_sent_tokenize(text)
