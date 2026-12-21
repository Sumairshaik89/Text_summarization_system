"""Evaluation package."""
from backend.app.evaluation.rouge import evaluate_summary
from backend.app.evaluation.metrics import calculate_metrics

__all__ = ["evaluate_summary", "calculate_metrics"]
