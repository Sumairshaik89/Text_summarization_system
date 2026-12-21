# System Architecture & Technical Design

## Multi-Input NLP Text Summarization System

---

## 1. High-Level Architectural Diagram

```
+-----------------------------------------------------------------------------------+
|                                 USER INTERFACE                                    |
|   React + Vite Modern Dashboard (Tabs: Text | PDF | DOCX | Image | Audio | URL)   |
+-----------------------------------------+-----------------------------------------+
                                          | REST API (HTTP / JSON / Multipart)
                                          v
+-----------------------------------------------------------------------------------+
|                              FASTAPI BACKEND GATEWAY                              |
|   /api/health  |  /api/upload/*  |  /api/summarize/*  |  /api/history  | /export  |
+-----------------------------------------+-----------------------------------------+
                                          |
        +---------------------------------+---------------------------------+
        |                                                                   |
        v                                                                   v
+-----------------------+                                         +-------------------+
|  MULTI-INPUT HANDLERS |                                         |  SERVICES LAYER   |
| • TextHandler         |                                         | • DocumentService |
| • PDFHandler (PyMuPDF)|                                         | • SummarizeService|
| • DocxHandler (docx)  |                                         | • HistoryService  |
| • ImageHandler (OCR)  |                                         +---------+---------+
| • AudioHandler (STT)  |                                                   |
| • ArticleHandler (BS4)|                                                   |
+-----------+-----------+                                                   |
            | Normalized Plain Text                                         |
            +---------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                             NLP PREPROCESSING ENGINE                              |
| 1. Text Cleaner (Unicode Normalization, Contractions, URL Strip)                  |
| 2. Sentence Segmenter (NLTK Punkt + Abbreviation Protection Rules)                |
| 3. Tokenizer & Stopword Filter (NLTK Corpora + Domain Filters)                    |
| 4. Lemmatizer with POS Tagging (WordNet) + Porter Stemmer Comparison              |
| 5. TF-IDF Matrix Vectorizer (Scikit-Learn Sublinear TF-IDF)                       |
| 6. Keyword Extraction (Mean TF-IDF + Frequency Analysis)                          |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                               SUMMARIZATION ENGINES                               |
|                                                                                   |
|  [ Extractive Engine ]       [ Abstractive Engine ]       [ Hybrid Engine ]       |
|  • TF-IDF Word Weight        • Singleton Transformer      • Stage 1: Extractive   |
|  • Position Heuristic          (DistilBART / T5)            Salience Filter       |
|  • Keyword Overlap           • Sentence-Aware Chunking    • Stage 2: Transformer  |
|  • Gaussian Length Penalty   • Map-Reduce Summarizer        Abstractive Generation|
|  • Title Cosine Sim                                                               |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                             EVALUATION & PERSISTENCE                              |
| • ROUGE Evaluator (ROUGE-1, ROUGE-2, ROUGE-L Precision / Recall / F1)             |
| • Compression Metrics & Latency Timer                                             |
| • SQLite Database Storage (SQLAlchemy ORM `summaries.db`)                         |
| • ReportLab PDF & TXT Exporter Engines                                            |
+-----------------------------------------------------------------------------------+
```

---

## 2. Directory Structure

```
NLP/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI entrypoint, middleware, lifespan
│   │   ├── api/
│   │   │   ├── routes_health.py        # System health & capabilities endpoint
│   │   │   ├── routes_upload.py        # File, OCR, Audio, URL upload handlers
│   │   │   ├── routes_summarize.py     # Summarize & ROUGE compare endpoints
│   │   │   ├── routes_history.py       # History query, fetch, delete endpoints
│   │   │   └── routes_export.py        # TXT & PDF downloadable export endpoints
│   │   ├── core/
│   │   │   ├── config.py               # Pydantic Settings & environment variables
│   │   │   └── logging.py              # Structured logging utility
│   │   ├── models/
│   │   │   ├── database.py             # SQLAlchemy engine & session dependency
│   │   │   └── history.py              # SQLite SummaryHistory ORM table schema
│   │   ├── schemas/
│   │   │   ├── documents.py            # Pydantic document extraction schemas
│   │   │   └── summarization.py        # Summarization requests, scores, & NLP analysis
│   │   ├── input_handlers/
│   │   │   ├── base.py                 # Abstract BaseInputHandler
│   │   │   ├── text_handler.py         # Direct plain text normalizer
│   │   │   ├── pdf_handler.py          # PyMuPDF extractor with scanned OCR fallback
│   │   │   ├── docx_handler.py         # python-docx parser for paragraphs & tables
│   │   │   ├── image_handler.py        # OpenCV image preprocessing + pytesseract OCR
│   │   │   ├── audio_handler.py        # Whisper / SpeechRecognition speech-to-text
│   │   │   └── article_handler.py      # Web article scraper using BeautifulSoup
│   │   ├── preprocessing/
│   │   │   ├── cleaner.py              # Text normalization & regex sanitation
│   │   │   ├── sentence_segmenter.py   # Sentence segmenter with abbreviation guards
│   │   │   ├── tokenizer.py            # Word tokenizer with punctuation control
│   │   │   ├── stopwords.py            # Stopword filtering & tracking
│   │   │   ├── lemmatizer.py           # POS-aware WordNet lemmatizer
│   │   │   ├── stemmer.py              # Porter stemmer for viva comparison
│   │   │   ├── keywords.py             # TF-IDF keyword extractor
│   │   │   └── pipeline.py             # Unified NLP Preprocessing & Viva Analysis
│   │   ├── summarization/
│   │   │   ├── base.py                 # Abstract BaseSummarizer & length calculator
│   │   │   ├── extractive.py           # Multi-feature TF-IDF sentence ranker
│   │   │   ├── abstractive.py          # Singleton Transformer summarizer
│   │   │   ├── hybrid.py               # Two-stage extractive + abstractive engine
│   │   │   └── chunking.py             # Sentence-aware chunker & recursive summarizer
│   │   ├── evaluation/
│   │   │   ├── rouge.py                # ROUGE-1, ROUGE-2, ROUGE-L scorer
│   │   │   └── metrics.py              # Compression ratio & word reduction metrics
│   │   ├── export/
│   │   │   └── pdf_exporter.py         # ReportLab PDF summary report generator
│   │   └── services/
│   │       ├── document_service.py     # Multi-format extraction coordinator
│   │       ├── summarization_service.py# Summarization & NLP orchestrator
│   │       └── history_service.py      # SQLite CRUD history repository
│   ├── tests/
│   │   ├── test_nlp_preprocessing.py   # Unit tests for cleaner, lemmas, TF-IDF
│   │   ├── test_input_handlers.py      # Unit tests for text, docx, pdf, URL
│   │   ├── test_summarization.py       # Unit tests for extractive, hybrid, chunking
│   │   ├── test_evaluation.py          # Unit tests for ROUGE scores & metrics
│   │   └── test_api.py                 # FastAPI TestClient API integration tests
│   ├── requirements.txt
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx              # Navigation & theme mode toggle
│   │   │   ├── InputSection.jsx        # Multi-tab unified input selector
│   │   │   ├── SummarizationControls.jsx# Mode, length preset & feature weight sliders
│   │   │   ├── SummaryResult.jsx       # Side-by-side comparison with copy & export
│   │   │   ├── NLPInspectorModal.jsx   # Deep Step-by-Step NLP Educational Visualizer
│   │   │   ├── EvaluationCard.jsx      # Live ROUGE-1/2/L calculation tester
│   │   │   ├── AudioRecorder.jsx       # Browser microphone recording & waveform
│   │   │   ├── StatisticsCard.jsx      # Animated metric tiles
│   │   │   └── KeywordsBadgeList.jsx   # Interactive keyword badges
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx           # Main summarization workspace
│   │   │   ├── HistoryPage.jsx         # SQLite history explorer
│   │   │   └── AcademicGuidePage.jsx   # Interactive Viva Q&A & algorithm viewer
│   │   ├── services/
│   │   │   └── api.js                  # Axios REST API client
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── data/
│   └── sample_documents/               # Test documents across 6 academic topics
│
├── .env.example
├── .gitignore
├── README.md
├── PROJECT_ARCHITECTURE.md
├── NLP_ALGORITHM.md
├── API_DOCUMENTATION.md
├── DEMO_GUIDE.md
├── VIVA_QUESTIONS.md
└── run_project.bat
```
