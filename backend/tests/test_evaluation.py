"""Automated tests for ROUGE Evaluation and Metrics calculation."""

import pytest
from backend.app.evaluation.rouge import evaluate_summary, compute_ngram_rouge, compute_lcs_length
from backend.app.evaluation.metrics import calculate_metrics


def test_ngram_rouge_computation():
    cand = ["the", "cat", "sat", "on", "the", "mat"]
    ref = ["the", "cat", "is", "on", "the", "mat"]
    
    r1 = compute_ngram_rouge(cand, ref, n=1)
    assert r1["precision"] > 0.7
    assert r1["recall"] > 0.7
    assert r1["f1"] > 0.7


def test_lcs_computation():
    cand = ["natural", "language", "processing", "is", "great"]
    ref = ["natural", "language", "understanding", "is", "great"]
    lcs = compute_lcs_length(cand, ref)
    assert lcs == 4  # natural, language, is, great


def test_evaluate_summary_with_reference():
    cand = "Machine learning algorithms analyze medical data to detect diseases early."
    ref = "Machine learning models analyze medical scans to detect diseases."
    
    eval_res = evaluate_summary(
        candidate_summary=cand,
        reference_summary=ref,
        original_words=30,
        summary_words=10,
        original_sentences=2,
        summary_sentences=1,
    )
    
    assert eval_res.has_reference is True
    assert eval_res.rouge_1_f1 is not None and eval_res.rouge_1_f1 > 0.5
    assert eval_res.rouge_2_f1 is not None
    assert eval_res.rouge_l_f1 is not None
    assert eval_res.compression_ratio > 0.0


def test_evaluate_summary_without_reference():
    cand = "Machine learning models analyze medical scans."
    eval_res = evaluate_summary(
        candidate_summary=cand,
        reference_summary=None,
        original_words=50,
        summary_words=6,
    )
    assert eval_res.has_reference is False
    assert eval_res.rouge_1_f1 is None
    assert eval_res.compression_ratio == 0.12
