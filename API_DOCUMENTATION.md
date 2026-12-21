# REST API Documentation

## Multi-Input NLP Text Summarization System

Interactive Swagger UI documentation is available at `http://localhost:8000/docs` when the backend is running.

---

### 1. Health & Capabilities

#### `GET /api/health`
Returns application status and detected hardware/library capabilities (PyTorch, CUDA, Tesseract OCR path, Whisper STT).

**Response (200 OK):**
```json
{
  "status": "healthy",
  "app_name": "Multi-Input NLP Text Summarization System",
  "python_version": "3.11.x",
  "environment": "development",
  "capabilities": {
    "tesseract_ocr": true,
    "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
    "pytorch": true,
    "cuda": false,
    "whisper_stt": true,
    "abstractive_model": "sshleifer/distilbart-cnn-12-6",
    "device": "cpu"
  }
}
```

#### `GET /api/models`
Returns available summarization engines, length presets, and default feature weights.

---

### 2. Multi-Format Input & Extraction

#### `POST /api/upload/file`
Uploads and extracts normalized text from any supported file format (`.pdf`, `.docx`, `.txt`, images, audio).

**Parameters (Multipart Form-Data):**
- `file`: File binary upload.
- `preprocess_mode` *(optional)*: `standard` | `threshold` | `denoise` (for OCR).

**Response (200 OK):**
```json
{
  "success": true,
  "input_type": "pdf",
  "source_name": "sample_climate_tech.pdf",
  "text": "Extracted normalized document plain text...",
  "word_count": 520,
  "sentence_count": 18,
  "metadata": {
    "page_count": 2,
    "is_scanned": false
  }
}
```

#### `POST /api/upload/url`
Scrapes main article content and metadata from a web URL.

**Request Body (JSON):**
```json
{
  "url": "https://en.wikipedia.org/wiki/Natural_language_processing"
}
```

#### `POST /api/upload/ocr`
Performs OCR directly on an uploaded image, newspaper clipping, or magazine scan.

#### `POST /api/upload/transcribe`
Transcribes spoken audio or microphone recording (WAV, MP3, M4A, WEBM) to text.

---

### 3. Summarization & NLP Analysis

#### `POST /api/summarize/text`
Performs text summarization on normalized text using the specified engine, calculates ROUGE evaluation if reference summary is provided, and returns comprehensive NLP analysis metadata.

**Request Body (JSON):**
```json
{
  "text": "Source document text to summarize...",
  "input_type": "text",
  "source_name": "Research Paper",
  "method": "extractive",
  "length_preset": "medium",
  "custom_percentage": 25.0,
  "target_sentence_count": null,
  "weight_tfidf": 0.40,
  "weight_position": 0.20,
  "weight_keyword": 0.20,
  "weight_length": 0.10,
  "weight_title": 0.10,
  "reference_summary": "Optional gold standard summary for ROUGE scoring",
  "include_nlp_analysis": true
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "input_type": "text",
  "source_name": "Research Paper",
  "method": "extractive",
  "length_preset": "medium",
  "original_text": "...",
  "summary_text": "...",
  "original_word_count": 450,
  "original_sentence_count": 16,
  "summary_word_count": 110,
  "summary_sentence_count": 4,
  "compression_ratio": 0.2444,
  "processing_time_ms": 32.5,
  "chunk_count": 1,
  "keywords": [
    { "keyword": "Artificial Intelligence", "score": 0.2854, "frequency": 6 },
    { "keyword": "Machine Learning", "score": 0.2140, "frequency": 4 }
  ],
  "evaluation": {
    "has_reference": true,
    "rouge_1_f1": 0.6521,
    "rouge_1_precision": 0.6812,
    "rouge_1_recall": 0.6254,
    "rouge_2_f1": 0.4215,
    "rouge_l_f1": 0.5890,
    "compression_ratio": 0.2444,
    "word_reduction_percent": 75.56
  },
  "nlp_analysis": {
    "original_char_count": 3120,
    "cleaned_char_count": 3080,
    "sentences_count": 16,
    "tokens_count": 450,
    "unique_tokens_count": 195,
    "stopwords_removed_count": 210,
    "stem_lemma_comparisons": [
      { "token": "running", "lemma": "run", "stem": "run", "pos_tag": "VBG" },
      { "token": "studies", "lemma": "study", "stem": "studi", "pos_tag": "NNS" }
    ],
    "sentence_scores": [
      {
        "index": 0,
        "text": "Opening sentence...",
        "tfidf_score": 0.85,
        "position_score": 1.0,
        "keyword_score": 0.75,
        "length_score": 0.90,
        "title_score": 0.80,
        "total_score": 0.865,
        "selected": true,
        "rank": 1
      }
    ]
  },
  "history_id": 14
}
```

#### `POST /api/summarize/compare`
Evaluates any candidate summary against a gold reference summary using ROUGE-1, ROUGE-2, and ROUGE-L.

---

### 4. History Management

#### `GET /api/history`
Query parameters: `limit` (default: 50), `offset`, `search`, `method`, `input_type`.

#### `GET /api/history/{id}`
Returns full details of a specific history record.

#### `DELETE /api/history/{id}`
Deletes a history record by ID.

#### `DELETE /api/history`
Clears all history records.

---

### 5. Document Exports

#### `POST /api/export/txt`
Downloads summary as a formatted text (`.txt`) file.

#### `POST /api/export/pdf`
Downloads summary as a styled academic report (`.pdf`) generated with ReportLab.
