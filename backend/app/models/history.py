"""SQLAlchemy model for storing summarization history."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from backend.app.models.database import Base


class SummaryHistory(Base):
    """Database entity to persist summarization requests and results."""

    __tablename__ = "summary_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    input_type = Column(String(50), nullable=False, index=True)  # text, pdf, docx, image, audio, url
    source_name = Column(String(255), nullable=True)             # filename, url, or 'Direct Input'
    method = Column(String(50), nullable=False)                  # extractive, abstractive, hybrid
    summary_length_preset = Column(String(50), nullable=True)    # short, medium, long, custom
    
    original_text = Column(Text, nullable=False)
    summary_text = Column(Text, nullable=False)
    
    original_word_count = Column(Integer, default=0)
    original_sentence_count = Column(Integer, default=0)
    summary_word_count = Column(Integer, default=0)
    summary_sentence_count = Column(Integer, default=0)
    compression_ratio = Column(Float, default=0.0)
    processing_time_ms = Column(Float, default=0.0)
    
    keywords_json = Column(Text, nullable=True)  # JSON string of extracted keywords
    metrics_json = Column(Text, nullable=True)   # JSON string for ROUGE or detailed scores
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        """Converts model instance to dictionary."""
        return {
            "id": self.id,
            "input_type": self.input_type,
            "source_name": self.source_name,
            "method": self.method,
            "summary_length_preset": self.summary_length_preset,
            "original_snippet": (self.original_text[:300] + "...") if len(self.original_text) > 300 else self.original_text,
            "summary_text": self.summary_text,
            "original_word_count": self.original_word_count,
            "original_sentence_count": self.original_sentence_count,
            "summary_word_count": self.summary_word_count,
            "summary_sentence_count": self.summary_sentence_count,
            "compression_ratio": self.compression_ratio,
            "processing_time_ms": self.processing_time_ms,
            "keywords_json": self.keywords_json,
            "metrics_json": self.metrics_json,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
