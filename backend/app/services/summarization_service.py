"""Summarization orchestration service coordinating NLP, engines, evaluation, and database history."""

import time
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from backend.app.summarization.extractive import ExtractiveSummarizer
from backend.app.summarization.abstractive import AbstractiveSummarizer
from backend.app.summarization.hybrid import HybridSummarizer
from backend.app.preprocessing.pipeline import NLPPreprocessingPipeline
from backend.app.evaluation.rouge import evaluate_summary
from backend.app.services.history_service import HistoryService
from backend.app.schemas.summarization import (
    SummarizationRequest,
    SummarizationResponse,
    NLPAnalysisResult,
    KeywordItem,
)
from backend.app.core.logging import logger


class SummarizationService:
    """Coordinates the end-to-end NLP summarization lifecycle."""

    def __init__(self):
        self.extractive_engine = ExtractiveSummarizer()
        self.abstractive_engine = AbstractiveSummarizer()
        self.hybrid_engine = HybridSummarizer()
        self.nlp_pipeline = NLPPreprocessingPipeline()

    def summarize(
        self, request: SummarizationRequest, db: Optional[Session] = None
    ) -> SummarizationResponse:
        """
        Executes text summarization according to requested configuration.
        """
        start_time = time.perf_counter()
        raw_text = request.text.strip()
        method = request.method.lower()

        logger.info(f"Summarization requested: method='{method}', length='{request.length_preset}', text_len={len(raw_text)}")

        # Step 1: Run NLP Preprocessing Pipeline
        pipeline_output = self.nlp_pipeline.process(raw_text)
        keywords = pipeline_output.get("keywords", [])

        # Step 2: Route to Summarization Engine
        engine_kwargs = {
            "length_preset": request.length_preset,
            "custom_percentage": request.custom_percentage or 20.0,
            "target_sentence_count": request.target_sentence_count,
            "document_title": request.document_title or request.source_name,
            "weight_overrides": {
                "weight_tfidf": request.weight_tfidf,
                "weight_position": request.weight_position,
                "weight_keyword": request.weight_keyword,
                "weight_length": request.weight_length,
                "weight_title": request.weight_title,
            },
        }

        sentence_scores = []
        chunk_count = 1

        if method == "abstractive":
            result = self.abstractive_engine.summarize(raw_text, **engine_kwargs)
            summary_text = result["summary"]
            chunk_count = result.get("chunk_count", 1)

            # Generate sentence scores for analysis
            ext_scores_res = self.extractive_engine.summarize(raw_text, **engine_kwargs)
            sentence_scores = ext_scores_res.get("sentence_scores", [])

        elif method == "hybrid":
            result = self.hybrid_engine.summarize(raw_text, **engine_kwargs)
            summary_text = result["summary"]
            chunk_count = result.get("chunk_count", 1)
            sentence_scores = result.get("sentence_scores", [])

        else:  # Default: extractive
            method = "extractive"
            result = self.extractive_engine.summarize(raw_text, **engine_kwargs)
            summary_text = result["summary"]
            sentence_scores = result.get("sentence_scores", [])

        end_time = time.perf_counter()
        processing_time_ms = (end_time - start_time) * 1000.0

        orig_word_count = result.get("original_word_count", len(raw_text.split()))
        orig_sent_count = result.get("original_sentence_count", len(pipeline_output.get("sentences", [])))
        summ_word_count = result.get("summary_word_count", len(summary_text.split()))
        summ_sent_count = result.get("summary_sentence_count", 1)

        comp_ratio = round(summ_word_count / orig_word_count, 4) if orig_word_count > 0 else 0.0

        # Step 3: Evaluation (ROUGE if reference summary provided)
        eval_scores = evaluate_summary(
            candidate_summary=summary_text,
            reference_summary=request.reference_summary,
            original_words=orig_word_count,
            summary_words=summ_word_count,
            original_sentences=orig_sent_count,
            summary_sentences=summ_sent_count,
        )

        # Step 4: NLP Analysis payload for Viva and Academic Demonstration
        nlp_analysis: Optional[NLPAnalysisResult] = None
        if request.include_nlp_analysis:
            nlp_analysis = self.nlp_pipeline.generate_analysis_payload(pipeline_output)
            nlp_analysis.sentence_scores = sentence_scores

        # Step 5: Persist to History Database
        history_id = None
        if db is not None:
            try:
                hist_entry = HistoryService.create_history_entry(
                    db=db,
                    input_type=request.input_type,
                    source_name=request.source_name or "Direct Input",
                    method=method,
                    summary_length_preset=request.length_preset,
                    original_text=raw_text,
                    summary_text=summary_text,
                    original_word_count=orig_word_count,
                    original_sentence_count=orig_sent_count,
                    summary_word_count=summ_word_count,
                    summary_sentence_count=summ_sent_count,
                    compression_ratio=comp_ratio,
                    processing_time_ms=processing_time_ms,
                    keywords=keywords,
                    metrics=eval_scores.model_dump(),
                )
                history_id = hist_entry.id
            except Exception as db_err:
                logger.warning(f"Failed to record history entry: {db_err}")

        return SummarizationResponse(
            success=True,
            input_type=request.input_type,
            source_name=request.source_name or "Direct Input",
            method=method,
            length_preset=request.length_preset,
            original_text=raw_text,
            summary_text=summary_text,
            original_word_count=orig_word_count,
            original_sentence_count=orig_sent_count,
            summary_word_count=summ_word_count,
            summary_sentence_count=summ_sent_count,
            compression_ratio=comp_ratio,
            processing_time_ms=round(processing_time_ms, 2),
            chunk_count=chunk_count,
            keywords=keywords,
            evaluation=eval_scores,
            nlp_analysis=nlp_analysis,
            history_id=history_id,
        )
