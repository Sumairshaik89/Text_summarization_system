"""Stemming module for educational NLP comparison with lemmatization."""

from typing import List


def simple_porter_stem(word: str) -> str:
    """Basic rule-based stemming fallback (Step 1 of Porter algorithm)."""
    w = word.lower()
    if len(w) > 4 and w.endswith("sses"):
        return w[:-2]
    if len(w) > 4 and w.endswith("ies"):
        return w[:-2]
    if len(w) > 3 and w.endswith("ss"):
        return w
    if len(w) > 3 and w.endswith("s"):
        return w[:-1]
    if len(w) > 4 and w.endswith("eed"):
        return w[:-1]
    if len(w) > 4 and w.endswith("ing"):
        return w[:-3]
    if len(w) > 4 and w.endswith("ed"):
        return w[:-2]
    return w


def stem_tokens(tokens: List[str]) -> List[str]:
    """Stems a list of tokens using PorterStemmer."""
    if not tokens:
        return []

    try:
        from nltk.stem import PorterStemmer
        stemmer = PorterStemmer()
        return [stemmer.stem(token.lower()) for token in tokens]
    except Exception:
        return [simple_porter_stem(token) for token in tokens]
