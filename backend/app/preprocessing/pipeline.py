"""Unified NLP Preprocessing Pipeline for academic analysis and downstream summarization."""

from typing import List, Dict, Any, Optional
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.app.preprocessing.cleaner import clean_text
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.tokenizer import tokenize_words
from backend.app.preprocessing.stopwords import remove_stopwords, get_stopwords
from backend.app.preprocessing.lemmatizer import lemmatize_with_pos
from backend.app.preprocessing.stemmer import stem_tokens
from backend.app.preprocessing.keywords import extract_keywords
from backend.app.schemas.summarization import (
    NLPAnalysisResult,
    StemLemmaComparison,
    KeywordItem,
)


class NLPPreprocessingPipeline:
    """
    Standardized NLP pipeline that preserves original sentences for summary reconstruction
    while producing tokenized, lemmatized, stopword-filtered representations for NLP models.
    """

    def __init__(self, extra_stopwords: Optional[set] = None):
        self.extra_stopwords = extra_stopwords or set()
        self.stopwords_set = get_stopwords(self.extra_stopwords)

    def process(self, raw_text: str) -> Dict[str, Any]:
        """
        Runs the full NLP pipeline on raw text.

        Returns:
            Dictionary with:
            - 'original_text': Unmodified input text
            - 'cleaned_text': Text cleaned of unwanted artifacts
            - 'sentences': List of natural sentences
            - 'sentence_tokens': List of token lists for each sentence
            - 'sentence_lemmas': List of lemma lists for each sentence
            - 'all_tokens': All flat tokens
            - 'filtered_tokens': Tokens without stopwords
            - 'removed_stopwords': List of removed stopwords
            - 'keywords': Extracted KeywordItem list
            - 'tfidf_vectorizer': Fitted TfidfVectorizer instance
            - 'tfidf_matrix': Computed TF-IDF matrix for sentences
            - 'feature_names': Vocabulary terms from TF-IDF
        """
        if not raw_text or not raw_text.strip():
            return {
                "original_text": "",
                "cleaned_text": "",
                "sentences": [],
                "sentence_tokens": [],
                "sentence_lemmas": [],
                "all_tokens": [],
                "filtered_tokens": [],
                "removed_stopwords": [],
                "keywords": [],
                "tfidf_vectorizer": None,
                "tfidf_matrix": None,
                "feature_names": [],
            }

        # Step 1: Text Cleaning
        cleaned_text = clean_text(raw_text)

        # Step 2: Sentence Segmentation
        sentences = segment_sentences(cleaned_text)
        if not sentences and cleaned_text:
            sentences = [cleaned_text]

        # Step 3: Sentence-level Tokenization & Lemmatization
        sentence_tokens: List[List[str]] = []
        sentence_lemmas: List[List[str]] = []
        all_tokens: List[str] = []
        all_removed_stopwords: List[str] = []
        all_filtered_tokens: List[str] = []

        for sent in sentences:
            tokens = tokenize_words(sent, lower=True, remove_punctuation=True)
            sentence_tokens.append(tokens)
            all_tokens.extend(tokens)

            # Filter stopwords
            filtered, removed = remove_stopwords(tokens, self.extra_stopwords)
            all_removed_stopwords.extend(removed)
            all_filtered_tokens.extend(filtered)

            # Lemmatize
            pos_tuples = lemmatize_with_pos(filtered)
            lemmas = [lemma for _, lemma, _ in pos_tuples]
            sentence_lemmas.append(lemmas)

        # Step 4: Keyword Extraction
        keywords = extract_keywords(cleaned_text, top_n=10)

        # Step 5: TF-IDF Vectorization over sentences
        tfidf_vectorizer = None
        tfidf_matrix = None
        feature_names = []

        try:
            # Join lemmatized sentence tokens for TF-IDF
            lemma_sentences = [" ".join(lemmas) for lemmas in sentence_lemmas if lemmas]
            if len(lemma_sentences) > 0 and any(len(s.strip()) > 0 for s in lemma_sentences):
                tfidf_vectorizer = TfidfVectorizer(
                    stop_words=list(self.stopwords_set),
                    token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9_-]{1,}\b",
                    min_df=1,
                    smooth_idf=True,
                    sublinear_tf=True,
                )
                # If only 1 sentence, vectorize sentences + full text
                fit_corpus = sentences if len(sentences) > 1 else [cleaned_text]
                tfidf_matrix = tfidf_vectorizer.fit_transform(fit_corpus)
                feature_names = list(tfidf_vectorizer.get_feature_names_out())
        except Exception:
            tfidf_vectorizer = None
            tfidf_matrix = None
            feature_names = []

        return {
            "original_text": raw_text,
            "cleaned_text": cleaned_text,
            "sentences": sentences,
            "sentence_tokens": sentence_tokens,
            "sentence_lemmas": sentence_lemmas,
            "all_tokens": all_tokens,
            "filtered_tokens": all_filtered_tokens,
            "removed_stopwords": all_removed_stopwords,
            "keywords": keywords,
            "tfidf_vectorizer": tfidf_vectorizer,
            "tfidf_matrix": tfidf_matrix,
            "feature_names": feature_names,
        }

    def generate_analysis_payload(self, pipeline_output: Dict[str, Any]) -> NLPAnalysisResult:
        """
        Generates structured educational NLP metadata for presentation and viva demonstrations.
        """
        raw_text = pipeline_output.get("original_text", "")
        cleaned_text = pipeline_output.get("cleaned_text", "")
        sentences = pipeline_output.get("sentences", [])
        all_tokens = pipeline_output.get("all_tokens", [])
        filtered_tokens = pipeline_output.get("filtered_tokens", [])
        removed_stopwords = pipeline_output.get("removed_stopwords", [])
        keywords = pipeline_output.get("keywords", [])
        feature_names = pipeline_output.get("feature_names", [])

        # Comparison of Stemming vs Lemmatization on sample unique words
        sample_words = list(dict.fromkeys(filtered_tokens))[:15]
        pos_results = lemmatize_with_pos(sample_words)
        stem_results = stem_tokens(sample_words)

        stem_lemma_comparisons: List[StemLemmaComparison] = []
        for i, (orig, lemma, pos) in enumerate(pos_results):
            stem = stem_results[i] if i < len(stem_results) else orig
            stem_lemma_comparisons.append(
                StemLemmaComparison(
                    token=orig,
                    lemma=lemma,
                    stem=stem,
                    pos_tag=pos,
                )
            )

        # Vocabulary preview with term frequencies
        term_counts = Counter(filtered_tokens)
        vocab_preview = [
            {"term": term, "count": count}
            for term, count in term_counts.most_common(20)
        ]

        # Unique token count
        unique_tokens = len(set(all_tokens))

        return NLPAnalysisResult(
            original_char_count=len(raw_text),
            cleaned_char_count=len(cleaned_text),
            sentences_count=len(sentences),
            tokens_count=len(all_tokens),
            unique_tokens_count=unique_tokens,
            stopwords_removed_count=len(removed_stopwords),
            sample_cleaned_tokens=filtered_tokens[:30],
            sample_stopwords_removed=list(dict.fromkeys(removed_stopwords))[:20],
            stem_lemma_comparisons=stem_lemma_comparisons,
            top_keywords=keywords,
            sentence_scores=[],  # populated after sentence scoring
            vocabulary_preview=vocab_preview,
        )
