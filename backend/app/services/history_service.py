"""History persistence and retrieval service for SQLite database."""

import json
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc

from backend.app.models.history import SummaryHistory
from backend.app.core.logging import logger


class HistoryService:
    """Manages CRUD database operations for summarization history."""

    @staticmethod
    def create_history_entry(
        db: Session,
        input_type: str,
        source_name: str,
        method: str,
        summary_length_preset: str,
        original_text: str,
        summary_text: str,
        original_word_count: int,
        original_sentence_count: int,
        summary_word_count: int,
        summary_sentence_count: int,
        compression_ratio: float,
        processing_time_ms: float,
        keywords: Optional[List[Any]] = None,
        metrics: Optional[Dict[str, Any]] = None,
    ) -> SummaryHistory:
        """Saves a completed summarization run into SQLite database."""
        keywords_json = None
        if keywords:
            kw_list = [k.model_dump() if hasattr(k, "model_dump") else k for k in keywords]
            keywords_json = json.dumps(kw_list)

        metrics_json = json.dumps(metrics) if metrics else None

        entry = SummaryHistory(
            input_type=input_type,
            source_name=source_name or "Direct Input",
            method=method,
            summary_length_preset=summary_length_preset,
            original_text=original_text,
            summary_text=summary_text,
            original_word_count=original_word_count,
            original_sentence_count=original_sentence_count,
            summary_word_count=summary_word_count,
            summary_sentence_count=summary_sentence_count,
            compression_ratio=compression_ratio,
            processing_time_ms=processing_time_ms,
            keywords_json=keywords_json,
            metrics_json=metrics_json,
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    @staticmethod
    def get_history(
        db: Session,
        limit: int = 50,
        offset: int = 0,
        search: Optional[str] = None,
        method: Optional[str] = None,
        input_type: Optional[str] = None,
    ) -> List[SummaryHistory]:
        """Retrieves history records with optional search and filters."""
        query = db.query(SummaryHistory)

        if search and search.strip():
            term = f"%{search.strip()}%"
            query = query.filter(
                (SummaryHistory.source_name.ilike(term))
                | (SummaryHistory.summary_text.ilike(term))
                | (SummaryHistory.original_text.ilike(term))
            )

        if method and method.strip():
            query = query.filter(SummaryHistory.method == method.strip().lower())

        if input_type and input_type.strip():
            query = query.filter(SummaryHistory.input_type == input_type.strip().lower())

        return query.order_by(desc(SummaryHistory.created_at)).offset(offset).limit(limit).all()

    @staticmethod
    def get_history_by_id(db: Session, history_id: int) -> Optional[SummaryHistory]:
        """Fetches a specific history item by primary key."""
        return db.query(SummaryHistory).filter(SummaryHistory.id == history_id).first()

    @staticmethod
    def delete_history_by_id(db: Session, history_id: int) -> bool:
        """Deletes a history record by ID."""
        item = db.query(SummaryHistory).filter(SummaryHistory.id == history_id).first()
        if not item:
            return False
        db.delete(item)
        db.commit()
        return True

    @staticmethod
    def clear_all_history(db: Session) -> int:
        """Deletes all history records."""
        deleted_count = db.query(SummaryHistory).delete()
        db.commit()
        return deleted_count
