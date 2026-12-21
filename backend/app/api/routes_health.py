"""System health and model configuration API endpoints."""

import sys
from fastapi import APIRouter
from backend.app.core.config import settings
from backend.app.input_handlers.image_handler import find_tesseract_executable

router = APIRouter(tags=["Health & System"])


@router.get("/health")
def get_health_status():
    """Returns application status and detected hardware/library capabilities."""
    tess_path = find_tesseract_executable()

    torch_available = False
    cuda_available = False
    try:
        import torch
        torch_available = True
        cuda_available = torch.cuda.is_available()
    except ImportError:
        pass

    whisper_available = False
    try:
        import whisper
        whisper_available = True
    except ImportError:
        pass

    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "python_version": sys.version,
        "environment": settings.APP_ENV,
        "capabilities": {
            "tesseract_ocr": bool(tess_path),
            "tesseract_path": tess_path,
            "pytorch": torch_available,
            "cuda": cuda_available,
            "whisper_stt": whisper_available,
            "abstractive_model": settings.TRANSFORMER_MODEL_NAME,
            "device": "cuda" if cuda_available and settings.TRANSFORMER_DEVICE == "cuda" else "cpu",
        },
    }


@router.get("/models")
def get_model_info():
    """Returns summarization models, length presets, and default feature weights."""
    return {
        "methods": [
            {
                "id": "extractive",
                "name": "Classical Extractive Summarizer",
                "description": "Multi-feature TF-IDF sentence scoring and ranking with original sequence preservation.",
                "local_only": True,
                "recommended_for": "Articles, technical reports, long documents, academic analysis.",
            },
            {
                "id": "abstractive",
                "name": "Transformer Abstractive Summarizer",
                "description": "Neural sequence-to-sequence summarization using Hugging Face Transformer with chunking.",
                "model_name": settings.TRANSFORMER_MODEL_NAME,
                "local_only": True,
                "recommended_for": "Concise natural language summaries and human-like paraphrasing.",
            },
            {
                "id": "hybrid",
                "name": "Two-Stage Hybrid Summarizer",
                "description": "Classical extractive salience filtering combined with neural Transformer generation.",
                "local_only": True,
                "recommended_for": "Large complex documents requiring high information density and fluent generation.",
            },
        ],
        "length_presets": [
            {"id": "short", "name": "Short Summary (~15%)", "ratio": 0.15},
            {"id": "medium", "name": "Medium Summary (~25%)", "ratio": 0.25},
            {"id": "long", "name": "Detailed Summary (~40%)", "ratio": 0.40},
            {"id": "custom", "name": "Custom Percentage / Target Sentences", "ratio": "variable"},
        ],
        "default_weights": {
            "weight_tfidf": settings.WEIGHT_TFIDF,
            "weight_position": settings.WEIGHT_POSITION,
            "weight_keyword": settings.WEIGHT_KEYWORD,
            "weight_length": settings.WEIGHT_LENGTH,
            "weight_title": settings.WEIGHT_TITLE,
        },
    }
