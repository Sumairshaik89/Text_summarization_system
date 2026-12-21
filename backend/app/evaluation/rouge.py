"""ROUGE Evaluation module calculating ROUGE-1, ROUGE-2, and ROUGE-L metrics."""

from typing import Dict, Any, Optional
from backend.app.schemas.summarization import EvaluationScores
from backend.app.core.logging import logger


def compute_ngram_rouge(candidate_tokens: list, reference_tokens: list, n: int = 1) -> Dict[str, float]:
    """Fallback n-gram ROUGE computation (Precision, Recall, F1)."""
    if len(candidate_tokens) < n or len(reference_tokens) < n:
        return {"f1": 0.0, "precision": 0.0, "recall": 0.0}

    # Generate n-grams
    def get_ngrams(tokens, n_val):
        return [tuple(tokens[i : i + n_val]) for i in range(len(tokens) - n_val + 1)]

    cand_ngrams = get_ngrams(candidate_tokens, n)
    ref_ngrams = get_ngrams(reference_tokens, n)

    cand_counts = {}
    for ng in cand_ngrams:
        cand_counts[ng] = cand_counts.get(ng, 0) + 1

    ref_counts = {}
    for ng in ref_ngrams:
        ref_counts[ng] = ref_counts.get(ng, 0) + 1

    overlap = 0
    for ng, count in cand_counts.items():
        if ng in ref_counts:
            overlap += min(count, ref_counts[ng])

    precision = overlap / len(cand_ngrams) if cand_ngrams else 0.0
    recall = overlap / len(ref_ngrams) if ref_ngrams else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    return {
        "f1": round(f1, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
    }


def compute_lcs_length(x: list, y: list) -> int:
    """Computes the Longest Common Subsequence (LCS) length for ROUGE-L."""
    m, n = len(x), len(y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def evaluate_summary(
    candidate_summary: str,
    reference_summary: Optional[str] = None,
    original_words: int = 0,
    summary_words: int = 0,
    original_sentences: int = 0,
    summary_sentences: int = 0,
) -> EvaluationScores:
    """
    Computes ROUGE metrics against reference summary (if provided) and reduction statistics.
    """
    comp_ratio = round(summary_words / original_words, 4) if original_words > 0 else 0.0
    word_reduction = round((1.0 - comp_ratio) * 100, 2) if original_words > 0 else 0.0
    sent_reduction = (
        round((1.0 - (summary_sentences / original_sentences)) * 100, 2)
        if original_sentences > 0
        else 0.0
    )

    if not reference_summary or not reference_summary.strip():
        return EvaluationScores(
            has_reference=False,
            compression_ratio=comp_ratio,
            word_reduction_percent=word_reduction,
            sentence_reduction_percent=sent_reduction,
        )

    try:
        from rouge_score import rouge_scorer

        scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
        scores = scorer.score(reference_summary, candidate_summary)

        return EvaluationScores(
            has_reference=True,
            rouge_1_f1=round(scores["rouge1"].fmeasure, 4),
            rouge_1_precision=round(scores["rouge1"].precision, 4),
            rouge_1_recall=round(scores["rouge1"].recall, 4),
            rouge_2_f1=round(scores["rouge2"].fmeasure, 4),
            rouge_2_precision=round(scores["rouge2"].precision, 4),
            rouge_2_recall=round(scores["rouge2"].recall, 4),
            rouge_l_f1=round(scores["rougeL"].fmeasure, 4),
            rouge_l_precision=round(scores["rougeL"].precision, 4),
            rouge_l_recall=round(scores["rougeL"].recall, 4),
            compression_ratio=comp_ratio,
            word_reduction_percent=word_reduction,
            sentence_reduction_percent=sent_reduction,
        )

    except Exception as e:
        logger.warning(f"rouge-score library evaluation failed ({e}), using internal N-gram/LCS calculation.")
        from backend.app.preprocessing.tokenizer import tokenize_words

        cand_tokens = tokenize_words(candidate_summary, lower=True, remove_punctuation=True)
        ref_tokens = tokenize_words(reference_summary, lower=True, remove_punctuation=True)

        r1 = compute_ngram_rouge(cand_tokens, ref_tokens, n=1)
        r2 = compute_ngram_rouge(cand_tokens, ref_tokens, n=2)

        lcs_len = compute_lcs_length(cand_tokens, ref_tokens)
        rl_prec = round(lcs_len / len(cand_tokens), 4) if cand_tokens else 0.0
        rl_rec = round(lcs_len / len(ref_tokens), 4) if ref_tokens else 0.0
        rl_f1 = (
            round((2 * rl_prec * rl_rec) / (rl_prec + rl_rec), 4)
            if (rl_prec + rl_rec) > 0
            else 0.0
        )

        return EvaluationScores(
            has_reference=True,
            rouge_1_f1=r1["f1"],
            rouge_1_precision=r1["precision"],
            rouge_1_recall=r1["recall"],
            rouge_2_f1=r2["f1"],
            rouge_2_precision=r2["precision"],
            rouge_2_recall=r2["recall"],
            rouge_l_f1=rl_f1,
            rouge_l_precision=rl_prec,
            rouge_l_recall=rl_rec,
            compression_ratio=comp_ratio,
            word_reduction_percent=word_reduction,
            sentence_reduction_percent=sent_reduction,
        )
