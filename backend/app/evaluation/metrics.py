"""Evaluation summary metrics calculations."""

from typing import Dict, Any
from backend.app.schemas.summarization import EvaluationScores


def calculate_metrics(
    original_text: str,
    summary_text: str,
    processing_time_ms: float,
    reference_summary: str = None,
) -> Dict[str, Any]:
    """Computes comprehensive quantitative performance and reduction metrics."""
    orig_words = len(original_text.split())
    summ_words = len(summary_text.split())

    comp_ratio = round(summ_words / orig_words, 4) if orig_words > 0 else 0.0
    reduction_pct = round((1.0 - comp_ratio) * 100, 2) if orig_words > 0 else 0.0

    return {
        "original_words": orig_words,
        "summary_words": summ_words,
        "compression_ratio": comp_ratio,
        "reduction_percentage": reduction_pct,
        "processing_time_ms": round(processing_time_ms, 2),
    }
