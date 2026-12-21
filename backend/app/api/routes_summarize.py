"""Summarization execution and evaluation API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.services.summarization_service import SummarizationService
from backend.app.schemas.summarization import (
    SummarizationRequest,
    SummarizationResponse,
    CompareRequest,
    CompareResponse,
)
from backend.app.evaluation.rouge import evaluate_summary

router = APIRouter(prefix="/summarize", tags=["Summarization"])
summarizer_service = SummarizationService()


@router.post("/text", response_model=SummarizationResponse)
def summarize_text(
    request: SummarizationRequest,
    db: Session = Depends(get_db),
):
    """
    Executes text summarization on normalized source text using Extractive,
    Abstractive (Transformer), or Hybrid engines, calculates ROUGE evaluation
    if reference text is provided, and returns comprehensive NLP analysis metadata.
    """
    if not request.text or len(request.text.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="Source text is too short to summarize (minimum 10 characters required).",
        )

    try:
        response = summarizer_service.summarize(request, db=db)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Summarization processing error: {str(e)}",
        )


@router.post("/compare", response_model=CompareResponse)
def compare_summaries(payload: CompareRequest = Body(...)):
    """
    Calculates ROUGE-1, ROUGE-2, and ROUGE-L evaluation metrics between a candidate
    generated summary and a gold standard reference summary.
    """
    if not payload.candidate_summary or not payload.reference_summary:
        raise HTTPException(
            status_code=400,
            detail="Both candidate summary and reference summary must be provided for ROUGE evaluation.",
        )

    cand_words = len(payload.candidate_summary.split())
    ref_words = len(payload.reference_summary.split())

    eval_scores = evaluate_summary(
        candidate_summary=payload.candidate_summary,
        reference_summary=payload.reference_summary,
        original_words=ref_words,
        summary_words=cand_words,
        original_sentences=len(payload.reference_summary.split(".")),
        summary_sentences=len(payload.candidate_summary.split(".")),
    )

    return CompareResponse(success=True, evaluation=eval_scores)
