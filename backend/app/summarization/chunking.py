"""Sentence-aware chunking and hierarchical summarization for long documents."""

from typing import List, Callable, Dict, Any, Optional
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.core.config import settings
from backend.app.core.logging import logger


class TextChunker:
    """
    Sentence-aware sliding window chunker that breaks large texts into semantically
    coherent blocks within model token limits without cutting mid-sentence.
    """

    def __init__(
        self,
        max_tokens_per_chunk: int = settings.CHUNK_MAX_TOKENS,
        overlap_tokens: int = settings.CHUNK_OVERLAP_TOKENS,
    ):
        self.max_tokens = max_tokens_per_chunk
        self.overlap_tokens = overlap_tokens

    def estimate_tokens(self, text: str) -> int:
        """Heuristic word-to-token count estimator (~1.3 tokens per word)."""
        words = text.split()
        return max(1, int(len(words) * 1.3))

    def split_into_chunks(self, text: str) -> List[str]:
        """
        Splits text into chunks at sentence boundaries.
        
        Returns:
            List of text chunks, each guaranteed to end at a complete sentence.
        """
        sentences = segment_sentences(text)
        if not sentences:
            return [text] if text.strip() else []

        chunks: List[str] = []
        current_chunk_sentences: List[str] = []
        current_chunk_token_count = 0

        for sentence in sentences:
            sent_token_est = self.estimate_tokens(sentence)

            # If adding this sentence exceeds chunk token limit
            if current_chunk_token_count + sent_token_est > self.max_tokens and current_chunk_sentences:
                chunk_str = " ".join(current_chunk_sentences)
                chunks.append(chunk_str)

                # Compute overlap sentences to maintain context continuity
                overlap_sentences: List[str] = []
                overlap_token_count = 0
                for prev_sent in reversed(current_chunk_sentences):
                    prev_tokens = self.estimate_tokens(prev_sent)
                    if overlap_token_count + prev_tokens <= self.overlap_tokens:
                        overlap_sentences.insert(0, prev_sent)
                        overlap_token_count += prev_tokens
                    else:
                        break

                current_chunk_sentences = list(overlap_sentences)
                current_chunk_token_count = overlap_token_count

            current_chunk_sentences.append(sentence)
            current_chunk_token_count += sent_token_est

        if current_chunk_sentences:
            chunk_str = " ".join(current_chunk_sentences)
            # Avoid duplicate if last chunk is identical to previous
            if not chunks or chunks[-1] != chunk_str:
                chunks.append(chunk_str)

        return chunks if chunks else [text]


def hierarchical_summarize(
    text: str,
    summarize_func: Callable[[str, Dict[str, Any]], str],
    chunker: Optional[TextChunker] = None,
    max_recursion_depth: int = 3,
    **kwargs,
) -> Dict[str, Any]:
    """
    Map-Reduce hierarchical summarization workflow for long documents:
    1. Split document into sentence-bounded chunks.
    2. Summarize each chunk independently (Map phase).
    3. Concatenate intermediate summaries (Reduce phase).
    4. If result is still too long, recursively summarize until target size is reached.
    """
    if chunker is None:
        chunker = TextChunker()

    chunks = chunker.split_into_chunks(text)
    num_chunks = len(chunks)

    if num_chunks <= 1:
        # Single chunk: summarize directly
        summary_text = summarize_func(text, **kwargs)
        return {
            "summary": summary_text,
            "chunk_count": 1,
            "intermediate_summaries": [summary_text],
        }

    logger.info(f"Hierarchical summarization initiated: {num_chunks} chunks detected.")
    intermediate_summaries: List[str] = []

    # Map Phase: Summarize each chunk
    for idx, chunk in enumerate(chunks):
        logger.info(f"Summarizing chunk {idx + 1}/{num_chunks} ({len(chunk.split())} words)...")
        # Per-chunk summary can be slightly shorter
        chunk_summary = summarize_func(chunk, **kwargs)
        if chunk_summary and chunk_summary.strip():
            intermediate_summaries.append(chunk_summary.strip())

    combined_summary_text = " ".join(intermediate_summaries)

    # Check if combined intermediate summary exceeds chunk limit and needs recursive reduction
    depth = 1
    while (
        chunker.estimate_tokens(combined_summary_text) > chunker.max_tokens
        and depth < max_recursion_depth
    ):
        logger.info(f"Combined summary ({len(combined_summary_text.split())} words) still exceeds limit. Recursing (depth={depth})...")
        sub_chunks = chunker.split_into_chunks(combined_summary_text)
        if len(sub_chunks) <= 1:
            combined_summary_text = summarize_func(combined_summary_text, **kwargs)
            break

        sub_summaries = [summarize_func(sc, **kwargs) for sc in sub_chunks]
        combined_summary_text = " ".join(sub_summaries)
        depth += 1

    return {
        "summary": combined_summary_text,
        "chunk_count": num_chunks,
        "intermediate_summaries": intermediate_summaries,
    }
