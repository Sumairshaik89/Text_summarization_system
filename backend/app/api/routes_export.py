"""Export API endpoints for downloading summaries as TXT or PDF documents."""

from fastapi import APIRouter, Response, Body, HTTPException
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

from backend.app.export.pdf_exporter import generate_summary_pdf

router = APIRouter(prefix="/export", tags=["Export"])


class ExportRequest(BaseModel):
    source_name: Optional[str] = "Direct Input"
    input_type: Optional[str] = "text"
    method: Optional[str] = "extractive"
    original_text: Optional[str] = ""
    summary_text: str
    original_words: Optional[int] = 0
    summary_words: Optional[int] = 0
    compression_ratio: Optional[float] = 0.0
    processing_time_ms: Optional[float] = 0.0
    keywords: Optional[List[Dict[str, Any]]] = None
    evaluation: Optional[Dict[str, Any]] = None


@router.post("/txt")
def export_as_txt(payload: ExportRequest = Body(...)):
    """Generates and returns a formatted plain text (.txt) document."""
    if not payload.summary_text:
        raise HTTPException(status_code=400, detail="Summary text cannot be empty.")

    orig_words = payload.original_words or len((payload.original_text or "").split())
    summ_words = payload.summary_words or len(payload.summary_text.split())
    comp_ratio = payload.compression_ratio or (round(summ_words / orig_words, 4) if orig_words > 0 else 0.0)

    lines = [
        "==================================================================",
        "          MULTI-INPUT NLP TEXT SUMMARIZATION SYSTEM",
        "==================================================================",
        f"Generated At:         {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Source Document:      {payload.source_name}",
        f"Input Format:         {payload.input_type.upper()}",
        f"Summarization Method: {payload.method.capitalize()}",
        "------------------------------------------------------------------",
        "DOCUMENT STATISTICS",
        "------------------------------------------------------------------",
        f"Original Word Count:  {orig_words} words",
        f"Summary Word Count:   {summ_words} words",
        f"Compression Ratio:    {comp_ratio:.2%}",
        f"Content Reduction:    {(1.0 - comp_ratio) * 100:.1f}%",
        f"Processing Time:      {payload.processing_time_ms:.1f} ms",
    ]

    if payload.keywords:
        kw_str = ", ".join(k.get("keyword", "") for k in payload.keywords[:8])
        lines.append(f"Key Extracted Topics: {kw_str}")

    lines.extend([
        "==================================================================",
        "SUMMARY",
        "==================================================================",
        "",
        payload.summary_text,
        "",
        "==================================================================",
        "End of Summary Report",
        "==================================================================",
    ])

    txt_content = "\n".join(lines)
    filename = f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    return Response(
        content=txt_content,
        media_type="text/plain",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/pdf")
def export_as_pdf(payload: ExportRequest = Body(...)):
    """Generates and returns a styled PDF document summary report."""
    if not payload.summary_text:
        raise HTTPException(status_code=400, detail="Summary text cannot be empty.")

    orig_words = payload.original_words or len((payload.original_text or "").split())
    summ_words = payload.summary_words or len(payload.summary_text.split())
    comp_ratio = payload.compression_ratio or (round(summ_words / orig_words, 4) if orig_words > 0 else 0.0)

    try:
        pdf_bytes = generate_summary_pdf(
            source_name=payload.source_name or "Direct Input",
            input_type=payload.input_type or "text",
            method=payload.method or "extractive",
            summary_text=payload.summary_text,
            original_words=orig_words,
            summary_words=summ_words,
            compression_ratio=comp_ratio,
            processing_time_ms=payload.processing_time_ms or 0.0,
            keywords=payload.keywords,
            evaluation=payload.evaluation,
        )

        filename = f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate PDF summary report: {str(e)}",
        )
