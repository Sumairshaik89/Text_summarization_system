"""Pydantic schemas for document extraction and input handling."""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, HttpUrl


class DocumentExtractionRequest(BaseModel):
    """Schema for direct text input or URL input extraction."""
    text: Optional[str] = Field(None, description="Plain text to process")
    url: Optional[str] = Field(None, description="URL of article to scrape")


class DocumentExtractionResponse(BaseModel):
    """Standard normalized document extraction output across all input handlers."""
    success: bool = True
    input_type: str = Field(..., description="Type of input: text, pdf, docx, image, audio, url")
    source_name: str = Field(..., description="File name, URL or 'Direct Input'")
    text: str = Field(..., description="Normalized extracted plain text")
    word_count: int = Field(0, description="Total word count of extracted text")
    sentence_count: int = Field(0, description="Total sentence count of extracted text")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata like pages, duration, confidence")
    message: Optional[str] = None


class OCRRequest(BaseModel):
    """Schema for image OCR options."""
    preprocess_mode: Optional[str] = Field("standard", description="standard, threshold, deskew, denoise")
    language: Optional[str] = Field("eng", description="OCR language code")


class AudioTranscriptionResponse(BaseModel):
    """Schema for audio transcription output."""
    success: bool = True
    transcript: str = Field(..., description="Transcribed text from speech")
    duration_seconds: Optional[float] = Field(None, description="Audio length in seconds")
    word_count: int = Field(0, description="Word count in transcript")
    language: Optional[str] = Field("en", description="Detected or configured language")
    message: Optional[str] = None
