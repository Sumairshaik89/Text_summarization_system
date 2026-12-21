# Academic Viva Questions and Answers

## 5th-Semester Natural Language Processing (NLP)

This document provides a comprehensive set of viva / oral examination questions and detailed answers explaining the theoretical foundations, algorithms, design choices, and implementation details of the **Multi-Input NLP Text Summarization System**.

---

### Table of Contents
1. [Core NLP Fundamentals](#1-core-nlp-fundamentals)
2. [Text Preprocessing Pipeline](#2-text-preprocessing-pipeline)
3. [Feature Extraction & TF-IDF](#3-feature-extraction--tf-idf)
4. [Extractive Summarization](#4-extractive-summarization)
5. [Abstractive Summarization & Transformers](#5-abstractive-summarization--transformers)
6. [Hybrid Summarization & Chunking](#6-hybrid-summarization--chunking)
7. [Multi-Input Handlers & OCR / Speech](#7-multi-input-handlers--ocr--speech)
8. [Evaluation Metrics & ROUGE](#8-evaluation-metrics--rouge)
9. [Architecture & Practical Considerations](#9-architecture--practical-considerations)

---

### 1. Core NLP Fundamentals

#### Q1: What is Natural Language Processing (NLP)?
**Answer:**
Natural Language Processing (NLP) is an interdisciplinary subfield of computer science, artificial intelligence, and computational linguistics concerned with giving computers the capability to process, understand, interpret, and generate human language in a valuable and semantically meaningful way.

#### Q2: What is Text Summarization?
**Answer:**
Text Summarization is the automated process of condensing a source document or collection of documents into a shorter version that retains the most salient semantic content, core facts, and overall narrative coherence of the original text.

#### Q3: What is the fundamental difference between Extractive and Abstractive Summarization?
**Answer:**
- **Extractive Summarization:** Selects the most informative sentences, passages, or phrases directly from the original document and concatenates them without altering individual words. It acts as an intelligent content filter.
- **Abstractive Summarization:** Generates novel sentences, paraphrasing and synthesizing information using sequence-to-sequence neural architectures (such as Transformers). It mimics human reading comprehension by creating new sentences not verbatim in the source text.

---

### 2. Text Preprocessing Pipeline

#### Q4: Why is Text Preprocessing necessary before summarization?
**Answer:**
Raw text contains noise such as HTML markup, non-standard punctuation, inconsistent capitalization, contractions, and high-frequency functional words. Preprocessing standardizes the input so algorithms can compute accurate statistics, token frequencies, and linguistic features without distortion.

#### Q5: What is Sentence Segmentation and why is rule-based fallback important?
**Answer:**
Sentence segmentation divides running text into distinct grammatical sentences. While simple punctuation splitting on periods (`.`) fails on abbreviations (`Dr.`, `e.g.`, `U.S.`) and decimal numbers (`3.14`), our system combines NLTK `sent_tokenize` with a rule-based regex protection mechanism to ensure sentence integrity without mid-word truncations.

#### Q6: What is Tokenization?
**Answer:**
Tokenization is the process of breaking a sequence of text into smaller discrete linguistic units called tokens (typically words, punctuation marks, or subwords).

#### Q7: What are Stopwords and why do we remove them during feature extraction?
**Answer:**
Stopwords are high-frequency functional words in a language (e.g., "the", "is", "at", "which", "and") that carry grammatical structure but minimal domain-specific semantic meaning. Removing stopwords prevents them from dominating word count and TF-IDF metrics, allowing salient content words to receive higher feature weights.
*Note:* Stopwords are filtered for TF-IDF scoring while the original sentences remain intact for final readable output.

#### Q8: What is the difference between Stemming and Lemmatization?
**Answer:**
- **Stemming:** A heuristic, rule-based algorithm (e.g., Porter Stemmer) that chops off common morphological suffixes (e.g., "running", "runs" $\rightarrow$ "run"; "better" $\rightarrow$ "better"; "studies" $\rightarrow$ "studi"). It may produce non-dictionary stems.
- **Lemmatization:** A vocabulary and morphological analysis process using a lexical database (WordNet) and Part-of-Speech (POS) tags to reduce words to their base grammatical dictionary form or *lemma* (e.g., "studies" [Noun] $\rightarrow$ "study"; "was" [Verb] $\rightarrow$ "be"; "better" [Adjective] $\rightarrow$ "good").

---

### 3. Feature Extraction & TF-IDF

#### Q9: What is TF-IDF and what does it measure?
**Answer:**
**TF-IDF (Term Frequency-Inverse Document Frequency)** is a numerical statistical measure that evaluates how important a word is to a specific document within a collection or corpus.
$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

#### Q10: How are Term Frequency (TF) and Inverse Document Frequency (IDF) mathematically formulated?
**Answer:**
1. **Term Frequency (TF):** Measures how frequently term $t$ appears in document/sentence $d$:
   $$\text{TF}(t, d) = \frac{\text{Count}(t, d)}{\sum_{w \in d} \text{Count}(w, d)}$$
2. **Inverse Document Frequency (IDF):** Measures the rarity of term $t$ across all $N$ sentences in corpus $D$:
   $$\text{IDF}(t, D) = \ln\left( \frac{1 + N}{1 + |\{d \in D : t \in d\}|} \right) + 1$$
Terms that appear frequently in a specific sentence but rarely across other sentences receive high TF-IDF scores.

#### Q11: How does Keyword Extraction work in our pipeline?
**Answer:**
The system treats the document's sentences as a mini-corpus, computes the TF-IDF matrix over unigram and bigram candidates (excluding stopwords), and calculates the mean TF-IDF weight for each term across sentences. The top-scoring terms are returned as ranked keywords with their term frequencies.

---

### 4. Extractive Summarization

#### Q12: How does our Extractive Summarizer score and rank sentences?
**Answer:**
We implement a multi-feature composite scoring formula combining five distinct linguistic heuristics:
$$\text{Score}(S_i) = w_{\text{tfidf}} \cdot \text{TFIDF}(S_i) + w_{\text{pos}} \cdot \text{Pos}(S_i) + w_{\text{kw}} \cdot \text{KW}(S_i) + w_{\text{len}} \cdot \text{Len}(S_i) + w_{\text{title}} \cdot \text{TitleSim}(S_i)$$

Where:
1. **TF-IDF Score ($\text{TFIDF}$):** Sum of TF-IDF word weights normalized by sentence length square root.
2. **Position Score ($\text{Pos}$):** Prioritizes introductory (lead) and concluding sentences according to journalistic and academic structure.
3. **Keyword Score ($\text{KW}$):** Percentage of top extracted domain keywords present in the sentence.
4. **Length Penalty ($\text{Len}$):** Bell-curve distribution favoring optimal sentences of 15–35 words while penalizing trivial fragments (<5 words) and run-on sentences.
5. **Title Similarity ($\text{TitleSim}$):** Cosine similarity between the TF-IDF vector of sentence $S_i$ and the document title / premise.

#### Q13: Why must selected extractive sentences be restored to original document order?
**Answer:**
If sentences are displayed in descending order of their numerical ranking, the narrative and chronological flow of the text is broken, resulting in disjointed output. Restoring original index order preserves discourse coherence and logical progression.

---

### 5. Abstractive Summarization & Transformers

#### Q14: What is a Transformer and why is it superior to RNNs/LSTMs for summarization?
**Answer:**
The Transformer architecture (Vaswani et al., 2017) utilizes **Self-Attention mechanisms** to process all tokens in a sequence simultaneously in parallel, eliminating the sequential bottleneck of RNNs and LSTMs. This enables the model to capture long-range semantic dependencies and contextual relationships across entire documents efficiently.

#### Q15: Which Transformer model is used in this project and why?
**Answer:**
We utilize `sshleifer/distilbart-cnn-12-6` (a distilled version of Facebook's BART architecture trained on the CNN/DailyMail summarization dataset).
- **Why BART/DistilBART?** BART is a bidirectional encoder and autoregressive decoder (Seq2Seq) specifically pretrained as a denoising autoencoder for text generation and summarization.
- **Why DistilBART?** It retains over 95% of full BART's performance while being lightweight (~1.2 GB) and capable of running smoothly on CPU on a student laptop.

#### Q16: How does the application prevent redundant reloading of Transformer models?
**Answer:**
We implement a **Thread-Safe Singleton Model Manager** (`TransformerModelManager`). The model and tokenizer are loaded into memory once on startup or upon the first abstractive request and cached for all subsequent calls.

---

### 6. Hybrid Summarization & Chunking

#### Q17: What is the Transformer Context Window / Token Limit problem, and how is it solved?
**Answer:**
Pretrained Transformers have a fixed maximum positional embedding length (typically 1024 tokens for BART). Directly passing a 20-page document causes truncation or memory crashes.
**Our Solution (Sentence-Aware Chunking & Hierarchical Summarization):**
1. **Map Phase:** Large documents are split into sentence-bounded chunks (e.g., 800 tokens with 100-token overlap).
2. Each chunk is summarized independently.
3. **Reduce Phase:** Intermediate chunk summaries are concatenated and, if necessary, recursively summarized until the desired target summary length is reached.

#### Q18: What is Hybrid Summarization and what are its advantages?
**Answer:**
Hybrid summarization combines classical extractive filtering with neural abstractive generation:
1. **Stage 1 (Extractive Filter):** Uses TF-IDF and sentence ranking to extract the top ~45% most salient content, stripping conversational filler and irrelevant noise.
2. **Stage 2 (Abstractive Synthesizer):** Passes the condensed, high-density text through the Transformer model to generate a fluent, grammatically cohesive summary.
**Advantage:** Minimizes hallucination risks, guarantees high information density, and easily fits within the model's context window.

---

### 7. Multi-Input Handlers & OCR / Speech

#### Q19: Explain the architectural principle of "Unified Text Normalization".
**Answer:**
Instead of creating isolated summarizers for PDF, Word, images, audio, and web pages, every input format is parsed by a dedicated handler and converted into a **normalized plain text object**. That single text object is then fed into the common NLP preprocessing and summarization pipeline.

#### Q20: How does the OCR pipeline work for Newspaper/Magazine Images?
**Answer:**
1. Image is loaded via Pillow.
2. **OpenCV Preprocessing:** Conversion to grayscale, Gaussian blur noise filtering, and Otsu adaptive thresholding / binarization to enhance text-background contrast.
3. **OCR Engine:** `pytesseract` extracts text and per-word confidence metrics.
4. Cleaned text is forwarded to the NLP pipeline.

#### Q21: How does Speech-To-Text work for Audio and Voice recordings?
**Answer:**
The frontend captures voice via HTML5 `MediaRecorder` API or accepts uploaded audio files (WAV, MP3, M4A). The backend processes audio using OpenAI's Whisper / SpeechRecognition to convert speech acoustics into timestamped, punctuated transcript text before NLP summarization.

---

### 8. Evaluation Metrics & ROUGE

#### Q22: What is ROUGE and what do ROUGE-1, ROUGE-2, and ROUGE-L measure?
**Answer:**
**ROUGE (Recall-Oriented Understudy for Gesting Evaluation)** evaluates automated summaries by comparing their n-gram overlaps with human-written reference summaries:
- **ROUGE-1:** Measures overlap of **unigrams** (single words) — assesses informativeness and content coverage.
- **ROUGE-2:** Measures overlap of **bigrams** (word pairs) — assesses fluency and phrase-level phrasing.
- **ROUGE-L:** Measures the **Longest Common Subsequence (LCS)** at the sentence level — assesses structural sentence flow and word order without requiring strict consecutive matching.

#### Q23: Why do we report Precision, Recall, and F1-Measure for ROUGE?
**Answer:**
- **Recall ($R$):** $\frac{\text{Number of overlapping n-grams}}{\text{Total n-grams in Reference summary}}$ (How much of the reference was captured?).
- **Precision ($P$):** $\frac{\text{Number of overlapping n-grams}}{\text{Total n-grams in Candidate summary}}$ (How concise and fluff-free is the candidate?).
- **F1-Score ($F_1$):** $2 \times \frac{P \times R}{P + R}$ (Harmonic mean balancing coverage and conciseness).

#### Q24: What is Compression Ratio?
**Answer:**
$$\text{Compression Ratio} = \frac{\text{Summary Word Count}}{\text{Original Word Count}}$$
$$\text{Content Reduction \%} = \left( 1 - \text{Compression Ratio} \right) \times 100\%$$

---

### 9. Architecture & Practical Considerations

#### Q25: Why is SQLite and SQLAlchemy used for the history feature?
**Answer:**
SQLite provides an ACID-compliant, zero-configuration embedded relational database stored locally in `summaries.db`. SQLAlchemy ORM abstracts SQL queries and schema modeling, enabling straightforward CRUD operations (saving summaries, keyword JSON, ROUGE scores, filtering by method or date).

#### Q26: What are the main limitations of the current system and future scope?
**Answer:**
- **Limitations:** Abstractive models on CPU require 2-5 seconds for generation; OCR accuracy degrades on low-resolution or heavily skewed images; multi-speaker audio overlap may reduce transcript accuracy.
- **Future Scope:** Multi-document cross-lingual summarization, integration of quantized local models (GGUF / ONNX Runtime), automatic query-focused summarization, and fine-tuning on domain-specific biomedical or legal corpora.
