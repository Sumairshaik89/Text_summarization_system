"""Lemmatization module with POS tagging support."""

from typing import List, Tuple, Optional
from backend.app.core.logging import logger

# Treebank POS prefix to WordNet POS tag mapping
POS_TAG_MAP = {
    "J": "a",  # Adjective (JJ, JJR, JJS)
    "V": "v",  # Verb (VB, VBD, VBG, VBN, VBP, VBZ)
    "N": "n",  # Noun (NN, NNS, NNP, NNPS)
    "R": "r",  # Adverb (RB, RBR, RBS)
}


def _get_wordnet_pos(treebank_tag: str) -> str:
    """Maps Penn Treebank POS tag to WordNet format ('n', 'v', 'a', 'r')."""
    if not treebank_tag:
        return "n"
    first_char = treebank_tag[0].upper()
    return POS_TAG_MAP.get(first_char, "n")


def simple_rule_lemmatize(word: str) -> str:
    """Heuristic fallback lemmatizer for basic English suffixes."""
    w = word.lower()
    if len(w) > 4 and w.endswith("ies") and not w.endswith("eies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("es") and (w.endswith("ches") or w.endswith("shes") or w.endswith("sses") or w.endswith("xes")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss") and not w.endswith("us") and not w.endswith("is"):
        return w[:-1]
    if len(w) > 4 and w.endswith("ing"):
        if len(w) > 5 and w[-4] == w[-5]:  # running -> run
            return w[:-4]
        return w[:-3]
    if len(w) > 4 and w.endswith("ed"):
        if len(w) > 5 and w[-3] == w[-4]:  # stopped -> stop
            return w[:-3]
        return w[:-2]
    return w


def lemmatize_with_pos(tokens: List[str]) -> List[Tuple[str, str, str]]:
    """
    Lemmatizes tokens considering their grammatical Part-of-Speech.

    Returns:
        List of tuples: (original_token, lemmatized_token, pos_tag)
    """
    if not tokens:
        return []

    results: List[Tuple[str, str, str]] = []
    try:
        import nltk
        from nltk.stem import WordNetLemmatizer
        tagged_tokens = nltk.pos_tag(tokens)
        lemmatizer = WordNetLemmatizer()

        for token, pos in tagged_tokens:
            wn_pos = _get_wordnet_pos(pos)
            lemma = lemmatizer.lemmatize(token.lower(), pos=wn_pos)
            results.append((token, lemma, pos))
        return results

    except Exception:
        for token in tokens:
            lemma = simple_rule_lemmatize(token)
            results.append((token, lemma, "UNK"))
        return results


def lemmatize_tokens(tokens: List[str]) -> List[str]:
    """Lemmatizes a list of word tokens."""
    lemma_results = lemmatize_with_pos(tokens)
    return [lemma for _, lemma, _ in lemma_results]
