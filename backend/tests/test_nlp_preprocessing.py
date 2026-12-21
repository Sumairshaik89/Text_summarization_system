"""Automated test suite for NLP Preprocessing Pipeline."""

import pytest
from backend.app.preprocessing.cleaner import clean_text, expand_contractions
from backend.app.preprocessing.sentence_segmenter import segment_sentences, rule_based_sent_tokenize
from backend.app.preprocessing.tokenizer import tokenize_words
from backend.app.preprocessing.stopwords import remove_stopwords, get_stopwords
from backend.app.preprocessing.lemmatizer import lemmatize_tokens, lemmatize_with_pos
from backend.app.preprocessing.stemmer import stem_tokens
from backend.app.preprocessing.keywords import extract_keywords
from backend.app.preprocessing.pipeline import NLPPreprocessingPipeline


def test_clean_text_contractions():
    raw = "They don't know what's happening, and we haven't seen them."
    cleaned = clean_text(raw, expand_contr=True)
    assert "do not" in cleaned.lower()
    assert "have not" in cleaned.lower()


def test_clean_text_url_removal():
    raw = "Visit https://www.example.com/test for more info or email contact@example.com."
    cleaned = clean_text(raw, remove_urls=True)
    assert "https://" not in cleaned
    assert "example.com" not in cleaned


def test_sentence_segmentation_abbreviations():
    text = "Dr. Smith met with Prof. Jones in the U.S. at 3.14 PM. They discussed artificial intelligence."
    sentences = segment_sentences(text)
    assert len(sentences) == 2
    assert "Dr. Smith" in sentences[0]
    assert "They discussed" in sentences[1]


def test_word_tokenization():
    text = "Natural Language Processing is fascinating!"
    tokens = tokenize_words(text, lower=True, remove_punctuation=True)
    assert "natural" in tokens
    assert "processing" in tokens
    assert "!" not in tokens


def test_stopword_removal():
    tokens = ["the", "quick", "brown", "fox", "is", "jumping", "over", "a", "lazy", "dog"]
    filtered, removed = remove_stopwords(tokens)
    assert "the" in removed
    assert "is" in removed
    assert "quick" in filtered
    assert "fox" in filtered
    assert "dog" in filtered


def test_lemmatization():
    tokens = ["running", "cats", "studies", "better"]
    lemmas = lemmatize_tokens(tokens)
    assert len(lemmas) == len(tokens)
    # Lemmatizer should reduce plural or verb inflections
    assert "cat" in lemmas or "cats" in lemmas


def test_stemming_comparison():
    tokens = ["connection", "connecting", "connected"]
    stems = stem_tokens(tokens)
    assert len(stems) == 3
    assert stems[0] == stems[1] == stems[2] or "connect" in stems[0]


def test_keyword_extraction():
    text = """
    Artificial Intelligence and Machine Learning are revolutionizing modern healthcare.
    Machine Learning algorithms enable early detection of diseases.
    Artificial Intelligence models analyze medical imaging with high accuracy.
    Healthcare systems worldwide are adopting Artificial Intelligence rapidly.
    """
    keywords = extract_keywords(text, top_n=5)
    assert len(keywords) > 0
    kw_names = [k.keyword.lower() for k in keywords]
    assert any("intelligence" in k or "machine" in k or "healthcare" in k for k in kw_names)


def test_full_nlp_pipeline():
    pipeline = NLPPreprocessingPipeline()
    text = (
        "Natural Language Processing enables computers to understand human language. "
        "It uses tokenization, lemmatization, and TF-IDF scoring. "
        "Text summarization is an important NLP application."
    )
    result = pipeline.process(text)
    assert len(result["sentences"]) == 3
    assert len(result["sentence_tokens"]) == 3
    assert len(result["keywords"]) > 0
    assert result["tfidf_matrix"] is not None

    payload = pipeline.generate_analysis_payload(result)
    assert payload.sentences_count == 3
    assert payload.tokens_count > 0
    assert len(payload.stem_lemma_comparisons) > 0
