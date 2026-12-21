"""Extractive Summarization Engine implementing configurable multi-feature sentence ranking."""

import math
from typing import Dict, Any, List, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.summarization.base import BaseSummarizer
from backend.app.preprocessing.pipeline import NLPPreprocessingPipeline
from backend.app.schemas.summarization import SentenceScoreItem


class ExtractiveSummarizer(BaseSummarizer):
    """
    Extractive summarization using multi-feature sentence scoring:
    1. TF-IDF word weight aggregation
    2. Sentence position weighting (Edmundson lead-sentence heuristic)
    3. High-frequency keyword overlap
    4. Sentence length normalization (bell-curve penalizing fragments & run-ons)
    5. Title/premise cosine similarity
    """

    def __init__(
        self,
        weight_tfidf: float = 0.40,
        weight_position: float = 0.20,
        weight_keyword: float = 0.20,
        weight_length: float = 0.10,
        weight_title: float = 0.10,
    ):
        self.weight_tfidf = weight_tfidf
        self.weight_position = weight_position
        self.weight_keyword = weight_keyword
        self.weight_length = weight_length
        self.weight_title = weight_title
        self.pipeline = NLPPreprocessingPipeline()

    def _normalize_array(self, arr: List[float]) -> List[float]:
        """Normalizes a list of floats to [0.0, 1.0] range."""
        if not arr:
            return []
        min_v, max_v = min(arr), max(arr)
        if max_v == min_v:
            return [1.0 if max_v > 0 else 0.0 for _ in arr]
        return [(v - min_v) / (max_v - min_v) for v in arr]

    def _calculate_position_scores(self, num_sentences: int) -> List[float]:
        """
        Calculates position score where opening sentences (and closing sentence)
        receive higher priority in accordance with news & academic structures.
        """
        if num_sentences <= 1:
            return [1.0]
        if num_sentences == 2:
            return [1.0, 0.8]

        scores: List[float] = []
        for i in range(num_sentences):
            if i == 0:
                scores.append(1.0)
            elif i == 1:
                scores.append(0.85)
            elif i == num_sentences - 1:
                scores.append(0.70)
            else:
                # Gradual decrease with minimum floor
                scores.append(max(0.20, 1.0 - (i / (num_sentences * 1.5))))
        return scores

    def _calculate_length_scores(self, sentences: List[str]) -> List[float]:
        """
        Bell-curve scoring favoring informative sentences of 12-35 words,
        penalizing very short fragments (<5 words) and run-ons (>50 words).
        """
        scores: List[float] = []
        optimal_len = 20.0
        std_dev = 12.0

        for s in sentences:
            word_count = len(s.split())
            if word_count < 4:
                scores.append(0.1)
            else:
                score = math.exp(-((word_count - optimal_len) ** 2) / (2 * (std_dev ** 2)))
                scores.append(round(score, 4))
        return scores

    def _calculate_keyword_scores(
        self, sentence_tokens: List[List[str]], keywords: List[Any]
    ) -> List[float]:
        """Calculates keyword overlap ratio for each sentence."""
        if not keywords:
            return [0.0] * len(sentence_tokens)

        keyword_set = {k.keyword.lower() for k in keywords}
        scores: List[float] = []

        for tokens in sentence_tokens:
            token_set = {t.lower() for t in tokens}
            overlap = len(token_set.intersection(keyword_set))
            score = overlap / max(1, len(keyword_set))
            scores.append(score)
        return scores

    def _calculate_tfidf_scores(
        self,
        sentences: List[str],
        tfidf_matrix,
        tfidf_vectorizer,
        sentence_tokens: List[List[str]],
    ) -> List[float]:
        """
        Aggregates TF-IDF scores for the non-stopword tokens in each sentence.
        """
        if tfidf_matrix is None or tfidf_vectorizer is None or len(sentences) == 0:
            return [1.0] * len(sentences)

        raw_scores: List[float] = []
        try:
            # If tfidf_matrix shape matches sentences
            if tfidf_matrix.shape[0] == len(sentences):
                for i in range(len(sentences)):
                    row = tfidf_matrix.getrow(i)
                    sum_val = float(row.sum())
                    # Normalize by number of meaningful tokens
                    num_words = max(1, len(sentence_tokens[i]))
                    raw_scores.append(sum_val / math.sqrt(num_words))
            else:
                # Compute TF-IDF per sentence directly
                sent_vectors = tfidf_vectorizer.transform(sentences)
                for i in range(len(sentences)):
                    row = sent_vectors.getrow(i)
                    sum_val = float(row.sum())
                    num_words = max(1, len(sentence_tokens[i]))
                    raw_scores.append(sum_val / math.sqrt(num_words))
        except Exception:
            raw_scores = [float(len(st)) for st in sentence_tokens]

        return self._normalize_array(raw_scores)

    def _calculate_title_scores(
        self,
        sentences: List[str],
        document_title: Optional[str],
        tfidf_vectorizer,
    ) -> List[float]:
        """Computes cosine similarity between each sentence and the document title."""
        if not sentences:
            return []

        # If no explicit title, use the opening sentence as the thesis/premise
        title_text = document_title.strip() if document_title and document_title.strip() else sentences[0]

        if not tfidf_vectorizer:
            return [0.5] * len(sentences)

        try:
            title_vec = tfidf_vectorizer.transform([title_text])
            sent_vecs = tfidf_vectorizer.transform(sentences)
            sims = cosine_similarity(sent_vecs, title_vec).ravel()
            return [float(s) for s in sims]
        except Exception:
            return [0.5] * len(sentences)

    def summarize(
        self,
        text: str,
        length_preset: str = "medium",
        custom_percentage: float = 20.0,
        target_sentence_count: Optional[int] = None,
        document_title: Optional[str] = None,
        weight_overrides: Optional[Dict[str, float]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Executes extractive summarization pipeline and returns summary + sentence scores.
        """
        # Feature weights
        w_tfidf = weight_overrides.get("weight_tfidf", self.weight_tfidf) if weight_overrides else self.weight_tfidf
        w_pos = weight_overrides.get("weight_position", self.weight_position) if weight_overrides else self.weight_position
        w_kw = weight_overrides.get("weight_keyword", self.weight_keyword) if weight_overrides else self.weight_keyword
        w_len = weight_overrides.get("weight_length", self.weight_length) if weight_overrides else self.weight_length
        w_title = weight_overrides.get("weight_title", self.weight_title) if weight_overrides else self.weight_title

        # Normalize weights so they sum to 1.0
        total_w = w_tfidf + w_pos + w_kw + w_len + w_title
        if total_w > 0:
            w_tfidf /= total_w
            w_pos /= total_w
            w_kw /= total_w
            w_len /= total_w
            w_title /= total_w

        # Run NLP preprocessing pipeline
        pipeline_res = self.pipeline.process(text)
        sentences = pipeline_res["sentences"]
        sentence_tokens = pipeline_res["sentence_tokens"]
        keywords = pipeline_res["keywords"]
        tfidf_matrix = pipeline_res["tfidf_matrix"]
        tfidf_vec = pipeline_res["tfidf_vectorizer"]

        total_sentences = len(sentences)
        if total_sentences == 0:
            return {
                "summary": "",
                "method": "extractive",
                "original_word_count": 0,
                "summary_word_count": 0,
                "original_sentence_count": 0,
                "summary_sentence_count": 0,
                "sentence_scores": [],
                "pipeline_res": pipeline_res,
            }

        if total_sentences == 1:
            score_item = SentenceScoreItem(
                index=0,
                text=sentences[0],
                tfidf_score=1.0,
                position_score=1.0,
                keyword_score=1.0,
                length_score=1.0,
                title_score=1.0,
                total_score=1.0,
                selected=True,
                rank=1,
            )
            return {
                "summary": sentences[0],
                "method": "extractive",
                "original_word_count": len(sentences[0].split()),
                "summary_word_count": len(sentences[0].split()),
                "original_sentence_count": 1,
                "summary_sentence_count": 1,
                "sentence_scores": [score_item],
                "pipeline_res": pipeline_res,
            }

        # Compute individual feature scores
        tfidf_scores = self._calculate_tfidf_scores(sentences, tfidf_matrix, tfidf_vec, sentence_tokens)
        position_scores = self._calculate_position_scores(total_sentences)
        keyword_scores = self._calculate_keyword_scores(sentence_tokens, keywords)
        length_scores = self._calculate_length_scores(sentences)
        title_scores = self._calculate_title_scores(sentences, document_title, tfidf_vec)

        # Composite sentence scores
        total_scores: List[float] = []
        for i in range(total_sentences):
            score = (
                w_tfidf * tfidf_scores[i]
                + w_pos * position_scores[i]
                + w_kw * keyword_scores[i]
                + w_len * length_scores[i]
                + w_title * title_scores[i]
            )
            total_scores.append(score)

        # Target sentence count
        target_k = self.calculate_target_sentence_count(
            total_sentences=total_sentences,
            length_preset=length_preset,
            custom_percentage=custom_percentage,
            explicit_target=target_sentence_count,
        )

        # Rank sentences descending by score
        ranked_indices = sorted(range(total_sentences), key=lambda i: total_scores[i], reverse=True)
        selected_indices_set = set(ranked_indices[:target_k])

        # Create sentence score objects for academic inspection
        sentence_score_items: List[SentenceScoreItem] = []
        rank_map = {idx: rank + 1 for rank, idx in enumerate(ranked_indices)}

        for i in range(total_sentences):
            sentence_score_items.append(
                SentenceScoreItem(
                    index=i,
                    text=sentences[i],
                    tfidf_score=round(tfidf_scores[i], 4),
                    position_score=round(position_scores[i], 4),
                    keyword_score=round(keyword_scores[i], 4),
                    length_score=round(length_scores[i], 4),
                    title_score=round(title_scores[i], 4),
                    total_score=round(total_scores[i], 4),
                    selected=(i in selected_indices_set),
                    rank=rank_map.get(i),
                )
            )

        # Re-order selected sentences back into original chronological order for readability!
        selected_in_order = [sentences[i] for i in range(total_sentences) if i in selected_indices_set]
        summary_text = " ".join(selected_in_order)

        original_words = sum(len(s.split()) for s in sentences)
        summary_words = len(summary_text.split())

        return {
            "summary": summary_text,
            "method": "extractive",
            "original_word_count": original_words,
            "summary_word_count": summary_words,
            "original_sentence_count": total_sentences,
            "summary_sentence_count": len(selected_in_order),
            "sentence_scores": sentence_score_items,
            "pipeline_res": pipeline_res,
        }
