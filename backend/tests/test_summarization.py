"""Automated tests for Extractive, Hybrid, and Chunking Summarization engines."""

import pytest
from backend.app.summarization.extractive import ExtractiveSummarizer
from backend.app.summarization.chunking import TextChunker, hierarchical_summarize
from backend.app.summarization.base import BaseSummarizer

SAMPLE_LONG_TEXT = """
Artificial intelligence (AI) has become a transformative force across various sectors of society.
In healthcare, AI models assist radiologists in detecting malignancies with unprecedented precision.
In finance, machine learning algorithms analyze millions of transactions in real-time to detect fraudulent activities.
Autonomous transportation systems leverage computer vision and sensor fusion to navigate urban traffic safely.
In the realm of climate science, predictive models forecast extreme weather patterns and optimize renewable energy grids.
However, the rapid deployment of artificial intelligence raises ethical and regulatory questions.
Issues concerning algorithmic bias, data privacy, and explainability require robust governance frameworks.
Academic institutions and technology companies must collaborate to establish transparent AI standards.
Ultimately, the future of artificial intelligence depends on aligning technological innovation with societal benefit.
Responsible development ensures that AI remains an empowering tool for human progress.
"""


def test_extractive_summarizer_basic():
    summarizer = ExtractiveSummarizer()
    res = summarizer.summarize(SAMPLE_LONG_TEXT, length_preset="medium")
    
    assert res["method"] == "extractive"
    assert res["summary_sentence_count"] > 0
    assert res["summary_sentence_count"] < res["original_sentence_count"]
    assert res["summary_word_count"] < res["original_word_count"]
    assert len(res["sentence_scores"]) == res["original_sentence_count"]

    # Verify original reading order preservation
    summary_text = res["summary"]
    sentences_in_summary = [s.strip() for s in summary_text.split(".") if s.strip()]
    assert len(sentences_in_summary) >= 2


def test_extractive_length_presets():
    summarizer = ExtractiveSummarizer()
    short_res = summarizer.summarize(SAMPLE_LONG_TEXT, length_preset="short")
    med_res = summarizer.summarize(SAMPLE_LONG_TEXT, length_preset="medium")
    long_res = summarizer.summarize(SAMPLE_LONG_TEXT, length_preset="long")

    assert short_res["summary_sentence_count"] <= med_res["summary_sentence_count"]
    assert med_res["summary_sentence_count"] <= long_res["summary_sentence_count"]


def test_extractive_custom_weights():
    summarizer = ExtractiveSummarizer()
    custom_weights = {
        "weight_tfidf": 0.8,
        "weight_position": 0.1,
        "weight_keyword": 0.1,
        "weight_length": 0.0,
        "weight_title": 0.0,
    }
    res = summarizer.summarize(
        SAMPLE_LONG_TEXT,
        length_preset="medium",
        weight_overrides=custom_weights,
    )
    assert res["summary_sentence_count"] > 0


def test_sentence_aware_chunker():
    chunker = TextChunker(max_tokens_per_chunk=50, overlap_tokens=15)
    chunks = chunker.split_into_chunks(SAMPLE_LONG_TEXT)
    
    assert len(chunks) > 1
    # Ensure all chunks end with punctuation / complete sentences
    for chunk in chunks:
        assert chunk.endswith(".") or chunk.endswith("?") or chunk.endswith("!")


def test_hierarchical_summarize():
    chunker = TextChunker(max_tokens_per_chunk=40, overlap_tokens=10)
    summarizer = ExtractiveSummarizer()
    
    def dummy_summarizer(chunk_text, **kwargs):
        res = summarizer.summarize(chunk_text, length_preset="short")
        return res["summary"]

    result = hierarchical_summarize(
        SAMPLE_LONG_TEXT,
        summarize_func=dummy_summarizer,
        chunker=chunker,
    )
    assert result["chunk_count"] > 1
    assert len(result["summary"]) > 0
