# Academic Project Demonstration Guide

## Step-by-Step Live Demo & Viva Walkthrough

This guide provides instructors, evaluators, and students with a structured sequence to demonstrate all capabilities of the **Multi-Input NLP Text Summarization System**.

---

### Phase 1: Setup & Starting the Application

1. **Start the System:**
   - Double-click `run_project.bat` (or start backend via `python -m uvicorn backend.app.main:app --port 8000` and frontend via `npm run dev --prefix frontend`).
2. Open your web browser and navigate to `http://localhost:5173`.
3. Verify that the **System Status Indicator** in the header displays `Backend Online` with detected capabilities (PyTorch, PyMuPDF, SQLite).

---

### Phase 2: Demonstrating Multi-Format Inputs (Unified Normalization)

#### Demo 1: Direct Plain Text & Sample Loader
1. On the **Paste Text** tab, click **"Load Sample Article"** and pick **"Artificial Intelligence in Healthcare"**.
2. Observe word count and sentence count auto-updating in real-time.
3. Select **Extractive** summarization mode and click **"Generate Summary"**.
4. Observe the instant condensation, compression ratio calculation (~75% reduction), and extracted keyword badges.

#### Demo 2: PDF Document Processing
1. Click the **Upload PDF** tab.
2. Drag and drop any academic paper or sample PDF from `data/sample_documents/`.
3. The system extracts text page-by-page, shows the page count and extracted word count, and displays the normalized text preview.
4. Click **"Generate Summary"** using **Hybrid** mode.

#### Demo 3: Microsoft Word (.docx) Processing
1. Click the **Upload Word** tab.
2. Select a `.docx` file. The backend parses paragraphs, headings, and tables into plain text.

#### Demo 4: Image & Newspaper OCR
1. Click the **Upload Image** tab.
2. Upload a newspaper or document screenshot.
3. Select preprocessing mode (e.g. **Otsu Threshold** for high contrast).
4. The system executes image denoising + Tesseract OCR and displays extracted text with OCR confidence percentage.

#### Demo 5: Live Voice Recording & Audio File
1. Click the **Audio / Voice** tab.
2. Either upload a WAV/MP3 file or click **"Record Voice"** (browser microphone recording).
3. Speak a 10-second summary of an academic topic, click Stop, and watch Speech-to-Text transcribe and summarize the speech.

#### Demo 6: Web Article URL Scraper
1. Click the **Article URL** tab.
2. Paste a news or Wikipedia URL (e.g., `https://en.wikipedia.org/wiki/Natural_language_processing`).
3. Click **"Extract Article"**. The scraper strips ads and navigation headers, extracting the core body text.

---

### Phase 3: Demonstrating the Core NLP Preprocessing & Viva Inspector

1. After generating a summary, click the **"Inspect NLP Pipeline (Viva Mode)"** button.
2. Walk the evaluator through the tabbed breakdown:
   - **Step 1: Text Cleaning:** Shows expansion of contractions, removal of URLs, and normalized characters.
   - **Step 2: Sentence Segmentation:** Lists every segmented sentence with boundary protection.
   - **Step 3: Tokens & Stopwords:** Displays total tokens, unique tokens, and the list of filtered stopwords.
   - **Step 4: Lemmatization vs Stemming:** Shows the side-by-side comparative table demonstrating POS-tagged WordNet lemmas vs Porter stems (e.g., `running` $\rightarrow$ `run`, `studies` $\rightarrow$ `study` vs `studi`).
   - **Step 5: TF-IDF Vocabulary:** Shows top terms ranked by their TF-IDF weight and document frequency.
   - **Step 6: Sentence Scoring & Ranking:** Shows the interactive bar chart and table displaying the exact formula weights ($\text{TF-IDF} \times 0.40 + \text{Position} \times 0.20 + \text{Keywords} \times 0.20 + \text{Length} \times 0.10 + \text{Title} \times 0.10$).

---

### Phase 4: Demonstrating Summarization Engines

1. **Extractive Mode:** Demonstrates formula-based sentence selection with document reading order preservation.
2. **Abstractive Mode (Transformer):** Demonstrates Seq2Seq deep learning paraphrasing using DistilBART.
3. **Hybrid Mode:** Demonstrates two-stage salience filtering + neural synthesis.
4. **Length Controls:** Test **Short (~15%)**, **Medium (~25%)**, **Long (~40%)**, and **Custom %** sliders.

---

### Phase 5: Demonstrating ROUGE Evaluation

1. In the **Summary Evaluation** panel, type or paste a reference summary into the **"Gold Standard Reference Summary"** box.
2. Click **"Compute ROUGE Scores"**.
3. Point out the live calculations:
   - **ROUGE-1 (Unigram Overlap):** Precision, Recall, F1
   - **ROUGE-2 (Bigram Overlap):** Precision, Recall, F1
   - **ROUGE-L (Longest Common Subsequence):** Precision, Recall, F1

---

### Phase 6: Demonstrating History & Document Exports

1. Open the **History** page / drawer to view past summaries stored in SQLite with full text search and timestamp records.
2. Click **"Download PDF"** to produce a ReportLab PDF summary report with metadata table, statistics, keywords, and summary text.
3. Click **"Download TXT"** to export as a formatted text file.
4. Open the **"Academic Guide & Viva"** page in the navigation bar to demonstrate the built-in 5th-semester viva answers and architectural flowcharts!
