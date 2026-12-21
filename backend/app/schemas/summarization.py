"""Pydantic schemas for summarization requests, responses, and NLP analysis inspection."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class KeywordItem(BaseModel):
    """Extracted keyword with TF-IDF weight and occurrence count."""
    keyword: str
    score: float = Field(..., description="TF-IDF importance score")
    frequency: int = Field(1, description="Term frequency in source")


class StemLemmaComparison(BaseModel):
    """Educational comparison between stemming and lemmatization for academic demo."""
    token: str
    lemma: str
    stem: str
    pos_tag: Optional[str] = None


class SentenceScoreItem(BaseModel):
    """Breakdown of individual sentence scores for academic explainability."""
    index: int
    text: str
    tfidf_score: float = 0.0
    position_score: float = 0.0
    keyword_score: float = 0.0
    length_score: float = 0.0
    title_score: float = 0.0
    total_score: float = 0.0
    selected: bool = False
    rank: Optional[int] = None


class NLPAnalysisResult(BaseModel):
    """Comprehensive NLP analysis payload for academic inspection & viva presentation."""
    original_char_count: int
    cleaned_char_count: int
    sentences_count: int
    tokens_count: int
    unique_tokens_count: int
    stopwords_removed_count: int
    sample_cleaned_tokens: List[str] = Field(default_factory=list)
    sample_stopwords_removed: List[str] = Field(default_factory=list)
    stem_lemma_comparisons: List[StemLemmaComparison] = Field(default_factory=list)
    top_keywords: List[KeywordItem] = Field(default_factory=list)
    sentence_scores: List[SentenceScoreItem] = Field(default_factory=list)
    vocabulary_preview: List[Dict[str, Any]] = Field(default_factory=list)


class EvaluationScores(BaseModel):
    """ROUGE scores and quantitative text reduction metrics."""
    has_reference: bool = False
    rouge_1_f1: Optional[float] = None
    rouge_1_precision: Optional[float] = None
    rouge_1_recall: Optional[float] = None
    rouge_2_f1: Optional[float] = None
    rouge_2_precision: Optional[float] = None
    rouge_2_recall: Optional[float] = None
    rouge_l_f1: Optional[float] = None
    rouge_l_precision: Optional[float] = None
    rouge_l_recall: Optional[float] = None
    compression_ratio: float = 0.0
    word_reduction_percent: float = 0.0
    sentence_reduction_percent: float = 0.0


class SummarizationRequest(BaseModel):
    """Unified request schema for triggering summarization on normalized text."""
    text: str = Field(..., min_length=10, description="Normalized source text to summarize")
    input_type: str = Field("text", description="text, pdf, docx, image, audio, url")
    source_name: Optional[str] = Field("Direct Input", description="Filename or URL")
    
    # Method
    method: str = Field("extractive", description="extractive, abstractive, hybrid")
    
    # Length Controls
    length_preset: str = Field("medium", description="short, medium, long, custom")
    custom_percentage: Optional[float] = Field(20.0, ge=5.0, le=90.0, description="Custom percentage 5-90%")
    target_sentence_count: Optional[int] = Field(None, ge=1, description="Explicit target sentence count")
    
    # Extractive Feature Weights (Optional overrides)
    weight_tfidf: Optional[float] = Field(0.40, ge=0.0, le=1.0)
    weight_position: Optional[float] = Field(0.20, ge=0.0, le=1.0)
    weight_keyword: Optional[float] = Field(0.20, ge=0.0, le=1.0)
    weight_length: Optional[float] = Field(0.10, ge=0.0, le=1.0)
    weight_title: Optional[float] = Field(0.10, ge=0.0, le=1.0)
    
    # Title context for title similarity feature
    document_title: Optional[str] = Field(None, description="Optional document title for similarity scoring")
    
    # Reference summary for ROUGE evaluation
    reference_summary: Optional[str] = Field(None, description="Gold reference summary to compute ROUGE against")
    
    # Educational flag
    include_nlp_analysis: bool = Field(True, description="Whether to include full NLP step-by-step breakdown")


class SummarizationResponse(BaseModel):
    """Unified API response containing generated summary, statistics, evaluation, and analysis."""
    success: bool = True
    input_type: str
    source_name: str
    method: str
    length_preset: str
    
    original_text: str
    summary_text: str
    
    original_word_count: int
    original_sentence_count: int
    summary_word_count: int
    summary_sentence_count: int
    
    compression_ratio: float
    processing_time_ms: float
    chunk_count: int = 1
    
    keywords: List[KeywordItem] = Field(default_factory=list)
    evaluation: EvaluationScores
    nlp_analysis: Optional[NLPAnalysisResult] = None
    
    history_id: Optional[int] = None
    message: Optional[str] = None


class CompareRequest(BaseModel):
    """Request schema for evaluating generated summary against reference summary."""
    candidate_summary: str
    reference_summary: str


class CompareResponse(BaseModel):
    """Response schema for ROUGE comparison between two texts."""
    success: bool = True
    evaluation: EvaluationScores
