"""Hybrid Summarization Engine combining Classical Extractive Filtering with Abstractive Generation."""

from typing import Dict, Any, Optional
from backend.app.summarization.base import BaseSummarizer
from backend.app.summarization.extractive import ExtractiveSummarizer
from backend.app.summarization.abstractive import AbstractiveSummarizer
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.core.logging import logger


class HybridSummarizer(BaseSummarizer):
    """
    Two-Stage Hybrid Summarizer:
    Stage 1: Extractive pre-filter uses TF-IDF and sentence feature scoring to prune 
             fluff/noise and retain top ~45% salient information.
    Stage 2: Abstractive Transformer synthesizes the salient extracted sentences into
             a fluent, cohesive, natural language summary.
    """

    def __init__(self):
        self.extractive = ExtractiveSummarizer()
        self.abstractive = AbstractiveSummarizer()

    def summarize(
        self,
        text: str,
        length_preset: str = "medium",
        custom_percentage: float = 20.0,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Executes two-stage Hybrid summarization pipeline.
        """
        sentences = segment_sentences(text)
        original_sentence_count = len(sentences)
        original_word_count = len(text.split())

        if original_sentence_count <= 2 or original_word_count < 30:
            # If text is already very short, run abstractive directly
            return self.abstractive.summarize(
                text=text,
                length_preset=length_preset,
                custom_percentage=custom_percentage,
                **kwargs,
            )

        # Stage 1: Extractive Salience Filtration (select ~45% top sentences)
        logger.info("Hybrid Stage 1: Running Extractive Sentence Selection...")
        extractive_res = self.extractive.summarize(
            text=text,
            length_preset="custom",
            custom_percentage=45.0,
            **kwargs,
        )
        salient_text = extractive_res["summary"]
        sentence_scores = extractive_res.get("sentence_scores", [])
        pipeline_res = extractive_res.get("pipeline_res")

        logger.info(
            f"Hybrid Stage 1 Complete: Condensed {original_sentence_count} sentences "
            f"to {extractive_res['summary_sentence_count']} salient sentences."
        )

        # Stage 2: Abstractive Generation over Salient Sentences
        logger.info("Hybrid Stage 2: Running Abstractive Transformer Generation...")
        abstractive_res = self.abstractive.summarize(
            text=salient_text,
            length_preset=length_preset,
            custom_percentage=custom_percentage,
            **kwargs,
        )

        summary_text = abstractive_res["summary"]
        summary_sentences = len(segment_sentences(summary_text))
        summary_words = len(summary_text.split())

        return {
            "summary": summary_text,
            "method": "hybrid",
            "original_word_count": original_word_count,
            "summary_word_count": summary_words,
            "original_sentence_count": original_sentence_count,
            "summary_sentence_count": summary_sentences,
            "chunk_count": abstractive_res.get("chunk_count", 1),
            "sentence_scores": sentence_scores,
            "pipeline_res": pipeline_res,
            "intermediate_extractive_summary": salient_text,
        }
