"""History management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.services.history_service import HistoryService

router = APIRouter(prefix="/history", tags=["History"])


@router.get("")
def list_history(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None),
    method: Optional[str] = Query(None),
    input_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Lists previous summarization history entries with search and filter capabilities."""
    entries = HistoryService.get_history(
        db=db,
        limit=limit,
        offset=offset,
        search=search,
        method=method,
        input_type=input_type,
    )
    return {
        "success": True,
        "count": len(entries),
        "items": [item.to_dict() for item in entries],
    }


@router.get("/{history_id}")
def get_history_detail(history_id: int, db: Session = Depends(get_db)):
    """Retrieves full details of a specific history entry."""
    entry = HistoryService.get_history_by_id(db=db, history_id=history_id)
    if not entry:
        raise HTTPException(status_code=404, detail="History entry not found.")

    res = entry.to_dict()
    res["original_text"] = entry.original_text
    return {"success": True, "item": res}


@router.delete("/{history_id}")
def delete_history_item(history_id: int, db: Session = Depends(get_db)):
    """Deletes a history record by ID."""
    deleted = HistoryService.delete_history_by_id(db=db, history_id=history_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="History entry not found.")
    return {"success": True, "message": f"History entry #{history_id} deleted successfully."}


@router.delete("")
def clear_all_history(db: Session = Depends(get_db)):
    """Deletes all history records from database."""
    count = HistoryService.clear_all_history(db=db)
    return {"success": True, "message": f"Deleted {count} history records."}
