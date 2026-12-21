"""Abstractive Summarization Engine using pretrained Hugging Face Transformers."""

import threading
from typing import Dict, Any, Optional
from backend.app.summarization.base import BaseSummarizer
from backend.app.summarization.chunking import TextChunker, hierarchical_summarize
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.preprocessing.sentence_segmenter import segment_sentences


class TransformerModelManager:
    """
    Thread-safe Singleton to load and cache the Hugging Face summarization model
    once in memory, avoiding redundant reloading overhead across API requests.
    """

    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self.model_name = settings.TRANSFORMER_MODEL_NAME
        self.pipeline = None
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if settings.TRANSFORMER_DEVICE == "cuda" else "cpu"
        self._is_loading = False

    @classmethod
    def get_instance(cls) -> "TransformerModelManager":
        with cls._lock:
            if cls._instance is None:
                cls._instance = TransformerModelManager()
            return cls._instance

    def load_model(self):
        """Loads the transformer model into memory if not already loaded."""
        if self.pipeline is not None:
            return

        with self._lock:
            if self.pipeline is not None:
                return
            logger.info(f"Loading Abstractive Transformer model: '{self.model_name}' on {self.device}...")
            try:
                import torch
                from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

                device_id = 0 if torch.cuda.is_available() and self.device == "cuda" else -1
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                self.pipeline = pipeline(
                    "summarization",
                    model=self.model,
                    tokenizer=self.tokenizer,
                    device=device_id,
                )
                logger.info(f"Transformer model '{self.model_name}' successfully loaded into memory.")
            except Exception as e:
                logger.error(f"Failed to load Transformer model '{self.model_name}': {e}")
                raise RuntimeError(
                    f"Transformer model loading failed ({e}). "
                    f"Ensure PyTorch and Transformers are installed and internet connection is available for first-time model caching."
                )


class AbstractiveSummarizer(BaseSummarizer):
    """
    Abstractive summarizer using a pretrained Seq2Seq Transformer model (BART/T5).
    Includes automatic chunking for handling long documents.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.TRANSFORMER_MODEL_NAME
        self.manager = TransformerModelManager.get_instance()
        self.chunker = TextChunker(
            max_tokens_per_chunk=settings.CHUNK_MAX_TOKENS,
            overlap_tokens=settings.CHUNK_OVERLAP_TOKENS,
        )

    def _generate_chunk_summary(
        self,
        chunk_text: str,
        min_length: int = 25,
        max_length: int = 140,
    ) -> str:
        """Runs transformer generation on a single text chunk."""
        self.manager.load_model()
        word_count = len(chunk_text.split())

        # Dynamic max/min length adjustment based on chunk size
        adj_max_length = min(max_length, max(30, int(word_count * 0.5)))
        adj_min_length = min(min_length, max(10, int(adj_max_length * 0.4)))

        result = self.manager.pipeline(
            chunk_text,
            max_length=adj_max_length,
            min_length=adj_min_length,
            do_sample=False,
            num_beams=4,
            truncation=True,
        )

        if result and len(result) > 0:
            return result[0]["summary_text"].strip()
        return ""

    def summarize(
        self,
        text: str,
        length_preset: str = "medium",
        custom_percentage: float = 20.0,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Generates abstractive summary using Transformer model with chunking support.
        """
        words = text.split()
        original_word_count = len(words)
        sentences = segment_sentences(text)
        original_sentence_count = len(sentences)

        if original_word_count < 15:
            # Short text: return directly or simple response
            return {
                "summary": text.strip(),
                "method": "abstractive",
                "original_word_count": original_word_count,
                "summary_word_count": original_word_count,
                "original_sentence_count": original_sentence_count,
                "summary_sentence_count": original_sentence_count,
                "chunk_count": 1,
            }

        # Preset length targets
        if length_preset == "short":
            min_len = 20
            max_len = 80
        elif length_preset == "long":
            min_len = 60
            max_len = 220
        elif length_preset == "custom":
            ratio = max(0.10, min(0.80, custom_percentage / 100.0))
            max_len = max(30, int(original_word_count * ratio))
            min_len = max(15, int(max_len * 0.4))
        else:  # medium
            min_len = 35
            max_len = 140

        # Execute single chunk or hierarchical summarization
        chunks = self.chunker.split_into_chunks(text)
        chunk_count = len(chunks)

        if chunk_count <= 1:
            summary_text = self._generate_chunk_summary(
                text, min_length=min_len, max_length=max_len
            )
        else:
            logger.info(f"Document requires chunking ({chunk_count} chunks). Running hierarchical summarization.")
            res = hierarchical_summarize(
                text=text,
                summarize_func=lambda chunk, **k: self._generate_chunk_summary(
                    chunk, min_length=min_len, max_length=max_len
                ),
                chunker=self.chunker,
            )
            summary_text = res["summary"]

        summary_words = len(summary_text.split())
        summary_sentences = len(segment_sentences(summary_text))

        return {
            "summary": summary_text,
            "method": "abstractive",
            "original_word_count": original_word_count,
            "summary_word_count": summary_words,
            "original_sentence_count": original_sentence_count,
            "summary_sentence_count": summary_sentences,
            "chunk_count": chunk_count,
        }
