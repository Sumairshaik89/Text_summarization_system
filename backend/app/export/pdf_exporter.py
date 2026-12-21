"""PDF Summary Report generator using ReportLab."""

import os
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from backend.app.core.config import settings
from backend.app.core.logging import logger


def generate_summary_pdf(
    source_name: str,
    input_type: str,
    method: str,
    summary_text: str,
    original_words: int,
    summary_words: int,
    compression_ratio: float,
    processing_time_ms: float,
    keywords: Optional[List[Dict[str, Any]]] = None,
    evaluation: Optional[Dict[str, Any]] = None,
    output_path: Optional[str] = None,
) -> bytes:
    """
    Generates a PDF document containing the summary, statistics, and metadata.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        output_path if output_path else buffer,
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=12,
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#334155"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SummaryBody",
        parent=styles["Normal"],
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=8,
    )
    meta_label = ParagraphStyle(
        "MetaLabel",
        parent=styles["Normal"],
        fontSize=9,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#475569"),
    )
    meta_val = ParagraphStyle(
        "MetaVal",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#1e293b"),
    )

    elements = []

    # Title Banner
    elements.append(Paragraph("MULTI-INPUT NLP TEXT SUMMARIZATION SYSTEM", title_style))
    elements.append(Paragraph(f"Academic Report & Summary Record — Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#6366f1"), spaceAfter=14))

    # Metadata & Statistics Table
    comp_pct = round((1.0 - compression_ratio) * 100, 1) if compression_ratio < 1 else 0.0
    meta_data = [
        [
            Paragraph("Source Document:", meta_label), Paragraph(source_name or "Direct Input", meta_val),
            Paragraph("Input Type:", meta_label), Paragraph(input_type.upper(), meta_val),
        ],
        [
            Paragraph("Summarization Engine:", meta_label), Paragraph(method.capitalize(), meta_val),
            Paragraph("Processing Time:", meta_label), Paragraph(f"{processing_time_ms:.1f} ms", meta_val),
        ],
        [
            Paragraph("Original Word Count:", meta_label), Paragraph(f"{original_words} words", meta_val),
            Paragraph("Summary Word Count:", meta_label), Paragraph(f"{summary_words} words", meta_val),
        ],
        [
            Paragraph("Compression Ratio:", meta_label), Paragraph(f"{compression_ratio:.2%}", meta_val),
            Paragraph("Content Reduction:", meta_label), Paragraph(f"{comp_pct}% reduced", meta_val),
        ],
    ]

    meta_table = Table(meta_data, colWidths=[1.4 * inch, 2.1 * inch, 1.4 * inch, 2.1 * inch])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 14))

    # Keywords Section
    if keywords:
        elements.append(Paragraph("Key Extracted Topics & NLP Features:", section_heading))
        kw_strings = [f"{k.get('keyword', '')} ({k.get('score', 0):.2f})" if isinstance(k, dict) else f"{getattr(k, 'keyword', '')}" for k in keywords[:8]]
        kw_paragraph = Paragraph(" • ".join(kw_strings), meta_val)
        elements.append(kw_paragraph)
        elements.append(Spacer(1, 10))

    # Evaluation Section if ROUGE is present
    if evaluation and evaluation.get("has_reference"):
        elements.append(Paragraph("ROUGE Evaluation Scores (vs Reference Summary):", section_heading))
        eval_data = [
            ["Metric", "F1-Measure", "Precision", "Recall"],
            ["ROUGE-1 (Unigrams)", f"{evaluation.get('rouge_1_f1', 0.0):.4f}", f"{evaluation.get('rouge_1_precision', 0.0):.4f}", f"{evaluation.get('rouge_1_recall', 0.0):.4f}"],
            ["ROUGE-2 (Bigrams)", f"{evaluation.get('rouge_2_f1', 0.0):.4f}", f"{evaluation.get('rouge_2_precision', 0.0):.4f}", f"{evaluation.get('rouge_2_recall', 0.0):.4f}"],
            ["ROUGE-L (LCS Sequence)", f"{evaluation.get('rouge_l_f1', 0.0):.4f}", f"{evaluation.get('rouge_l_precision', 0.0):.4f}", f"{evaluation.get('rouge_l_recall', 0.0):.4f}"],
        ]
        eval_table = Table(eval_data, colWidths=[2.2 * inch, 1.6 * inch, 1.6 * inch, 1.6 * inch])
        eval_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#3730a3")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ]))
        elements.append(eval_table)
        elements.append(Spacer(1, 10))

    # Summary Section
    elements.append(Paragraph("Executive Summary:", section_heading))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1"), spaceAfter=8))

    # Split summary paragraphs
    summary_paragraphs = summary_text.split("\n\n")
    for para in summary_paragraphs:
        if para.strip():
            elements.append(Paragraph(para.strip(), body_style))

    # Footer note
    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0"), spaceAfter=6))
    elements.append(Paragraph("Natural Language Processing (NLP) Academic System — Automated Text Summarization Pipeline", subtitle_style))

    doc.build(elements)

    if output_path:
        with open(output_path, "rb") as f:
            return f.read()
    else:
        buffer.seek(0)
        return buffer.getvalue()
