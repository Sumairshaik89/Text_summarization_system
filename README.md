<<<<<<< HEAD
# Multi-Input NLP Text Summarization System

**A Complete, Working, Production-Quality Academic Project for 5th-Semester Natural Language Processing (NLP).**

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)
![React](https://img.shields.io/badge/React-18+-61DAFB.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.2+-EE4C2C.svg)
![HuggingFace](https://img.shields.io/badge/Transformers-DistilBART-yellow.svg)
![License](https://img.shields.io/badge/Academic-Project-purple.svg)

---

## 1. Project Overview

The **Multi-Input NLP Text Summarization System** is an end-to-end academic NLP application designed to demonstrate both foundational computational linguistics (tokenization, lemmatization, stopword removal, TF-IDF vectorization, multi-feature sentence ranking) and modern deep learning (Transformer-based sequence-to-sequence summarization and hierarchical Map-Reduce chunking).

The system features a **Unified Text Normalization Architecture**: it accepts 10 different input formats (Plain Text, PDFs, Microsoft Word `.docx`, Images, Newspaper scans, Magazine articles, Audio files, Voice recordings, and Web Article URLs), standardizes them into a normalized text representation, and executes a common NLP pipeline.

---

## 2. Key Features & Academic Highlights

- **Multi-Format Input System:**
  - **Plain Text:** Real-time text area with live character, word, and sentence counters.
  - **PDF Documents:** PyMuPDF (`fitz`) extraction, page-by-page parsing, and OCR fallback for scanned PDFs.
  - **Microsoft Word (.docx):** Structured extraction of headings, body paragraphs, and data tables.
  - **Images & Newspaper Scans:** Computer vision preprocessing (grayscale, Otsu thresholding, noise reduction) + Tesseract OCR.
  - **Audio & Voice Recordings:** In-browser microphone recorder + Whisper / SpeechRecognition speech-to-text.
  - **Web Article Scraper:** BeautifulSoup / Readability parsing with ad/navigation noise filtering.
- **Three Summarization Engines:**
  - **Classical Extractive Summarizer:** Multi-feature weighted formula ($\text{TF-IDF} \times 0.40 + \text{Position} \times 0.20 + \text{Keywords} \times 0.20 + \text{Length} \times 0.10 + \text{Title} \times 0.10$) with chronological sentence restoration.
  - **Abstractive Summarizer:** Hugging Face Transformer (`sshleifer/distilbart-cnn-12-6` or `t5-small`) running locally without external paid APIs.
  - **Two-Stage Hybrid Summarizer:** Classical extractive salience pre-filter $\rightarrow$ Transformer neural synthesis.
- **Long Document Handling:** Sentence-aware sliding-window chunking with overlap and Map-Reduce recursive summarization.
- **Interactive NLP Viva Inspector:** Complete step-by-step visual breakdown of the NLP pipeline:
  - Text Cleaning & Contraction Expansion
  - Sentence Boundaries & Abbreviations Protection
  - Tokenization & Stopword Filtering
  - Lemmatization (WordNet + POS tags) vs Stemming (Porter) Comparison
  - TF-IDF Term Weights & Vocabulary
  - Sentence Scoring & Ranking Chart
- **Evaluation & Metrics:** ROUGE-1, ROUGE-2, and ROUGE-L calculations (Precision, Recall, F1), compression ratio, and processing latency.
- **History & Exports:** SQLite database history persistence, one-click TXT download, and formatted ReportLab PDF summary report generation.
- **Academic Viva Guide:** Built-in viva questions and answers page explaining core NLP concepts.

---

## 3. Technology Stack

- **Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy, SQLite
- **NLP & Feature Extraction:** NLTK, spaCy, Scikit-Learn, NumPy, Pandas
- **Deep Learning:** PyTorch, Hugging Face Transformers, Tokenizers
- **Document & Media Processing:** PyMuPDF, python-docx, Pillow, OpenCV, pytesseract, SpeechRecognition / Whisper, BeautifulSoup4
- **Evaluation:** rouge-score
- **PDF Generation:** ReportLab
- **Frontend:** React 18, Vite, Lucide Icons, Custom Responsive CSS Design System

---

## 4. Quick Start Guide

### Prerequisites
- Python 3.11+
- Node.js v18+ and npm

### Automated Start (Windows)
Double-click `run_project.bat` to automatically install dependencies and launch both servers.

### Manual Start

#### 1. Backend Setup
```bash
# Navigate to project root
cd NLP

# Install Python dependencies
pip install -r backend/requirements.txt

# Run FastAPI backend server
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
The backend will be running at `http://localhost:8000` (API Docs at `http://localhost:8000/docs`).

#### 2. Frontend Setup
```bash
# In a separate terminal, navigate to frontend
cd NLP/frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 5. Running Automated Tests

Run the full pytest suite to verify all input handlers, NLP preprocessing, summarization engines, and API endpoints:

```bash
pytest backend/tests -v
```

---

## 6. Project Documentation

- **[PROJECT_ARCHITECTURE.md](file:///NLP/PROJECT_ARCHITECTURE.md):** Architectural diagrams, data flow, and directory structure.
- **[NLP_ALGORITHM.md](file:///NLP/NLP_ALGORITHM.md):** Mathematical formulas, TF-IDF derivations, scoring functions, and ROUGE mathematics.
- **[API_DOCUMENTATION.md](file:///NLP/API_DOCUMENTATION.md):** Complete REST API specification with sample requests/responses.
- **[VIVA_QUESTIONS.md](file:///NLP/VIVA_QUESTIONS.md):** Comprehensive academic viva questions & answers.
- **[DEMO_GUIDE.md](file:///NLP/DEMO_GUIDE.md):** Step-by-step presentation and demo walkthrough.
=======
# Text_summarization_system
>>>>>>> cf7520bdae6ae534d9c90503d7bb478855f1c535
