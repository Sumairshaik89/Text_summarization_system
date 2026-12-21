"""Keyword extraction module using TF-IDF and frequency analysis."""

from collections import Counter
from typing import List, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from backend.app.schemas.summarization import KeywordItem
from backend.app.preprocessing.stopwords import get_stopwords


def extract_keywords(
    text: str,
    top_n: int = 10,
    min_word_length: int = 3,
    ngram_range: tuple = (1, 2),
    custom_stopwords: Optional[set] = None,
) -> List[KeywordItem]:
    """
    Extracts top keywords and key phrases using TF-IDF scoring and frequency analysis.

    Args:
        text: Source document text.
        top_n: Number of keywords to return.
        min_word_length: Minimum character length of single-word keywords.
        ngram_range: (min_n, max_n) tuple for n-grams.
        custom_stopwords: Optional extra stopwords to omit.

    Returns:
        List of KeywordItem objects containing keyword, score, and frequency.
    """
    if not text or len(text.strip()) < 10:
        return []

    stopwords_set = list(get_stopwords(custom_stopwords))

    try:
        vectorizer = TfidfVectorizer(
            ngram_range=ngram_range,
            stop_words=stopwords_set,
            max_features=100,
            token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9_-]{2,}\b",
        )

        # Treat document sentences as individual documents for TF-IDF corpus if possible
        from backend.app.preprocessing.sentence_segmenter import segment_sentences
        sentences = segment_sentences(text)
        if len(sentences) < 2:
            sentences = [text]

        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()

        # Mean TF-IDF score across sentences
        mean_tfidf = np.asarray(tfidf_matrix.mean(axis=0)).ravel()

        # Term frequencies in the entire text (case-insensitive)
        lower_text = text.lower()
        items: List[KeywordItem] = []

        top_indices = mean_tfidf.argsort()[::-1]
        for idx in top_indices:
            term = feature_names[idx]
            # Filter out terms that are too short
            if len(term) < min_word_length:
                continue

            score = float(mean_tfidf[idx])
            if score <= 0.0:
                continue

            freq = lower_text.count(term)
            items.append(KeywordItem(
                keyword=term.title() if len(term.split()) > 1 else term.capitalize(),
                score=round(score, 4),
                frequency=max(freq, 1),
            ))

            if len(items) >= top_n:
                break

        return items

    except Exception:
        # Fallback to pure term frequency
        from backend.app.preprocessing.tokenizer import tokenize_words
        from backend.app.preprocessing.stopwords import remove_stopwords

        raw_tokens = tokenize_words(text, lower=True, remove_punctuation=True)
        filtered, _ = remove_stopwords(raw_tokens)
        filtered = [t for t in filtered if len(t) >= min_word_length]

        counts = Counter(filtered)
        total_count = sum(counts.values()) or 1
        items: List[KeywordItem] = []

        for term, freq in counts.most_common(top_n):
            score = round(freq / total_count, 4)
            items.append(KeywordItem(
                keyword=term.capitalize(),
                score=score,
                frequency=freq,
            ))
        return items
