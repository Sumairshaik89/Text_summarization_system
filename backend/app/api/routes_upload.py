"""Upload and document extraction API endpoints."""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Body
from typing import Optional
from backend.app.services.document_service import DocumentService
from backend.app.schemas.documents import (
    DocumentExtractionResponse,
    DocumentExtractionRequest,
    AudioTranscriptionResponse,
)
from backend.app.core.config import settings
from backend.app.core.logging import logger

router = APIRouter(prefix="/upload", tags=["Upload & Extraction"])
doc_service = DocumentService()


@router.post("/file", response_model=DocumentExtractionResponse)
async def upload_document_file(
    file: UploadFile = File(...),
    preprocess_mode: Optional[str] = Form("standard"),
):
    """
    Uploads and extracts normalized text from any supported file format:
    PDF, Word (.docx), Plain Text (.txt), Images (PNG/JPG/etc.), or Audio (WAV/MP3/etc.).
    """
    filename = file.filename or "uploaded_file"
    file_bytes = await file.read()

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(file_bytes) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE / (1024*1024):.1f} MB.",
        )

    result = doc_service.process_file_input(
        file_bytes=file_bytes,
        filename=filename,
        content_type=file.content_type,
        preprocess_mode=preprocess_mode,
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error_message", "Failed to extract text from the uploaded file."),
        )

    return DocumentExtractionResponse(
        success=True,
        input_type=result.get("input_type", "file"),
        source_name=result.get("source_name", filename),
        text=result.get("text", ""),
        word_count=result.get("word_count", 0),
        sentence_count=result.get("sentence_count", 0),
        metadata=result.get("metadata", {}),
    )


@router.post("/url", response_model=DocumentExtractionResponse)
async def extract_from_url(payload: DocumentExtractionRequest = Body(...)):
    """
    Fetches article content from a web URL and returns normalized clean text.
    """
    if not payload.url or not payload.url.strip():
        raise HTTPException(status_code=400, detail="Article URL must be provided.")

    result = doc_service.process_url_input(payload.url.strip())

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error_message", "Failed to extract article from URL."),
        )

    return DocumentExtractionResponse(
        success=True,
        input_type="url",
        source_name=result.get("source_name", payload.url),
        text=result.get("text", ""),
        word_count=result.get("word_count", 0),
        sentence_count=result.get("sentence_count", 0),
        metadata=result.get("metadata", {}),
    )


@router.post("/ocr", response_model=DocumentExtractionResponse)
async def ocr_image(
    file: UploadFile = File(...),
    preprocess_mode: Optional[str] = Form("standard"),
):
    """
    Performs OCR on an uploaded image/newspaper/magazine snapshot.
    """
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")

    result = doc_service.image_handler.extract_text(
        source=file_bytes, preprocess_mode=preprocess_mode
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error_message", "OCR processing failed."),
        )

    return DocumentExtractionResponse(
        success=True,
        input_type="image",
        source_name=file.filename or "Image OCR",
        text=result.get("text", ""),
        word_count=result.get("word_count", 0),
        sentence_count=result.get("sentence_count", 0),
        metadata=result.get("metadata", {}),
    )


@router.post("/transcribe", response_model=AudioTranscriptionResponse)
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcribes spoken audio or microphone recording.
    """
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    result = doc_service.audio_handler.extract_text(
        source=file_bytes, filename=file.filename
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error_message", "Audio transcription failed."),
        )

    return AudioTranscriptionResponse(
        success=True,
        transcript=result.get("text", ""),
        duration_seconds=result.get("metadata", {}).get("duration_seconds"),
        word_count=result.get("word_count", 0),
        language="en",
    )
