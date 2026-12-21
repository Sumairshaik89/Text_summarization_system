"""Stopword filtering and management module."""

from typing import List, Set, Tuple, Optional

# Standard English stopword list for reliable offline operation
DEFAULT_ENGLISH_STOPWORDS: Set[str] = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
    "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
    "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
    "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
    "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i",
    "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's",
    "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself",
    "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought",
    "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
    "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
    "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
    "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
    "they've", "this", "those", "through", "to", "too", "under", "until", "up",
    "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were",
    "weren't", "what", "what's", "when", "when's", "where", "where's", "which",
    "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would",
    "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours",
    "yourself", "yourselves", "also", "thus", "however", "therefore", "furthermore"
}


def get_stopwords(extra_stopwords: Optional[Set[str]] = None) -> Set[str]:
    """Returns the combined set of English stopwords."""
    stopwords_set = set(DEFAULT_ENGLISH_STOPWORDS)
    try:
        from nltk.corpus import stopwords
        stopwords_set.update(stopwords.words("english"))
    except Exception:
        pass

    if extra_stopwords:
        stopwords_set.update({w.lower() for w in extra_stopwords})

    return stopwords_set


def remove_stopwords(
    tokens: List[str],
    extra_stopwords: Optional[Set[str]] = None,
    keep_case: bool = False,
) -> Tuple[List[str], List[str]]:
    """
    Removes stopwords from a token list.

    Returns:
        Tuple containing:
        - filtered_tokens: Tokens with stopwords removed.
        - removed_stopwords: List of stopwords that were detected and removed.
    """
    stopwords_set = get_stopwords(extra_stopwords)
    filtered_tokens: List[str] = []
    removed_stopwords: List[str] = []

    for token in tokens:
        lower_token = token.lower()
        if lower_token in stopwords_set:
            removed_stopwords.append(token if keep_case else lower_token)
        else:
            filtered_tokens.append(token)

    return filtered_tokens, removed_stopwords
