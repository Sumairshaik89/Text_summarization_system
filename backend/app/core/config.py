"""Application configuration settings using pydantic-settings."""

import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for backend NLP application."""

    APP_NAME: str = "Multi-Input NLP Text Summarization System"
    APP_ENV: str = "development"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # Database
    DATABASE_URL: str = "sqlite:///./summaries.db"

    # File storage paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    DATA_DIR: Path = BASE_DIR / "data"

    # Upload constraints (25 MB max)
    MAX_UPLOAD_SIZE: int = 25 * 1024 * 1024
    ALLOWED_EXTENSIONS: set = {
        ".txt",
        ".pdf",
        ".docx",
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".tiff",
        ".wav",
        ".mp3",
        ".m4a",
        ".ogg",
        ".webm",
    }

    # OCR Config
    TESSERACT_CMD: str = ""

    # Abstractive Summarization Transformer Model
    TRANSFORMER_MODEL_NAME: str = "sshleifer/distilbart-cnn-12-6"
    TRANSFORMER_DEVICE: str = "cpu"
    TRANSFORMER_MAX_INPUT_TOKENS: int = 1024
    TRANSFORMER_MAX_SUMMARY_TOKENS: int = 150
    TRANSFORMER_MIN_SUMMARY_TOKENS: int = 30

    # Default Extractive Feature Weights (sum to 1.0)
    WEIGHT_TFIDF: float = 0.40
    WEIGHT_POSITION: float = 0.20
    WEIGHT_KEYWORD: float = 0.20
    WEIGHT_LENGTH: float = 0.10
    WEIGHT_TITLE: float = 0.10

    # Chunking Configuration
    CHUNK_MAX_TOKENS: int = 800
    CHUNK_OVERLAP_TOKENS: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
os.makedirs(settings.DATA_DIR, exist_ok=True)
