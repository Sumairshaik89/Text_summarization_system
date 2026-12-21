import React, { useState, useRef } from 'react';
import {
  FileText,
  FileUp,
  FileType,
  Image as ImageIcon,
  Mic,
  Globe,
  UploadCloud,
  CheckCircle2,
  AlertCircle,
  Loader2,
  BookOpen,
  Trash2
} from 'lucide-react';
import { uploadFile, extractFromUrl, ocrImage } from '../services/api';
import AudioRecorder from './AudioRecorder';
import { SAMPLE_ARTICLES } from '../utils/sampleData';

export default function InputSection({
  text,
  setText,
  inputType,
  setInputType,
  sourceName,
  setSourceName,
  docMetadata,
  setDocMetadata,
  onError,
}) {
  const [activeTab, setActiveTab] = useState('text');
  const [isLoading, setIsLoading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [ocrMode, setOcrMode] = useState('standard');
  const [urlInput, setUrlInput] = useState('');
  const fileInputRef = useRef(null);

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    setInputType(tab);
  };

  const handleFileUpload = async (file) => {
    if (!file) return;
    setIsLoading(true);
    try {
      let res;
      if (activeTab === 'image') {
        res = await ocrImage(file, ocrMode);
      } else {
        res = await uploadFile(file, ocrMode);
      }

      if (res.success) {
        setText(res.text);
        setSourceName(res.source_name || file.name);
        setDocMetadata(res.metadata || {});
      }
    } catch (err) {
      onError(err.message || 'Failed to extract text from file.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleUrlSubmit = async (e) => {
    e.preventDefault();
    if (!urlInput.trim()) return;
    setIsLoading(true);
    try {
      const res = await extractFromUrl(urlInput.trim());
      if (res.success) {
        setText(res.text);
        setSourceName(res.source_name || urlInput);
        setDocMetadata(res.metadata || {});
      }
    } catch (err) {
      onError(err.message || 'Failed to extract article from URL.');
    } finally {
      setIsLoading(false);
    }
  };

  const loadSample = (sample) => {
    setText(sample.text);
    setSourceName(sample.title);
    setInputType('text');
    setDocMetadata({ category: sample.category, referenceSummary: sample.referenceSummary });
  };

  const wordCount = text.trim() ? text.trim().split(/\s+/).length : 0;
  const charCount = text.length;

  return (
    <div className="glass-card" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* Header and Sample Loader */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
        <div>
          <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>1. Select Input Format</h2>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            All multi-inputs are normalized to unified text for the NLP engine
          </p>
        </div>

        {/* Sample Article Picker */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <BookOpen size={16} style={{ color: 'var(--primary)' }} />
          <select
            className="form-select"
            style={{ width: 'auto', fontSize: '0.82rem', padding: '6px 10px' }}
            onChange={(e) => {
              const selected = SAMPLE_ARTICLES.find((s) => s.id === e.target.value);
              if (selected) loadSample(selected);
            }}
            defaultValue=""
          >
            <option value="" disabled>Load Sample Article...</option>
            {SAMPLE_ARTICLES.map((s) => (
              <option key={s.id} value={s.id}>
                {s.title} ({s.category})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Input Tabs Switcher */}
      <div className="input-tabs-header">
        <button
          className={`input-tab ${activeTab === 'text' ? 'active' : ''}`}
          onClick={() => handleTabChange('text')}
        >
          <FileText size={16} />
          Paste Text
        </button>

        <button
          className={`input-tab ${activeTab === 'pdf' ? 'active' : ''}`}
          onClick={() => handleTabChange('pdf')}
        >
          <FileUp size={16} />
          PDF Document
        </button>

        <button
          className={`input-tab ${activeTab === 'docx' ? 'active' : ''}`}
          onClick={() => handleTabChange('docx')}
        >
          <FileType size={16} />
          Word (.docx)
        </button>

        <button
          className={`input-tab ${activeTab === 'image' ? 'active' : ''}`}
          onClick={() => handleTabChange('image')}
        >
          <ImageIcon size={16} />
          Image / OCR
        </button>

        <button
          className={`input-tab ${activeTab === 'audio' ? 'active' : ''}`}
          onClick={() => handleTabChange('audio')}
        >
          <Mic size={16} />
          Audio / Voice
        </button>

        <button
          className={`input-tab ${activeTab === 'url' ? 'active' : ''}`}
          onClick={() => handleTabChange('url')}
        >
          <Globe size={16} />
          Article URL
        </button>
      </div>

      {/* Tab Content Areas */}
      {activeTab === 'pdf' && (
        <div
          className={`dropzone-box ${isDragging ? 'dragover' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            type="file"
            ref={fileInputRef}
            accept=".pdf"
            style={{ display: 'none' }}
            onChange={(e) => handleFileUpload(e.target.files[0])}
          />
          <div className="dropzone-icon">
            <UploadCloud size={24} />
          </div>
          <div>
            <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>Upload PDF Document</div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Drag & drop or click to browse (PyMuPDF with scanned OCR fallback)
            </div>
          </div>
        </div>
      )}

      {activeTab === 'docx' && (
        <div
          className={`dropzone-box ${isDragging ? 'dragover' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            type="file"
            ref={fileInputRef}
            accept=".docx,.doc"
            style={{ display: 'none' }}
            onChange={(e) => handleFileUpload(e.target.files[0])}
          />
          <div className="dropzone-icon">
            <FileType size={24} />
          </div>
          <div>
            <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>Upload Microsoft Word Document</div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Extracts paragraphs, headings, and tables (.docx)
            </div>
          </div>
        </div>
      )}

      {activeTab === 'image' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              Preprocessing Mode:
            </span>
            <select
              className="form-select"
              value={ocrMode}
              onChange={(e) => setOcrMode(e.target.value)}
              style={{ width: 'auto', fontSize: '0.82rem', padding: '6px 10px' }}
            >
              <option value="standard">Standard (Grayscale & Contrast)</option>
              <option value="threshold">Otsu Threshold (Newspaper / Scans)</option>
              <option value="denoise">Denoise (Median Blur)</option>
            </select>
          </div>

          <div
            className={`dropzone-box ${isDragging ? 'dragover' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              type="file"
              ref={fileInputRef}
              accept="image/*"
              style={{ display: 'none' }}
              onChange={(e) => handleFileUpload(e.target.files[0])}
            />
            <div className="dropzone-icon">
              <ImageIcon size={24} />
            </div>
            <div>
              <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>Upload Image / Newspaper / Magazine</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                PNG, JPG, TIFF, BMP (OpenCV preprocessing + Tesseract OCR)
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'audio' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <AudioRecorder
            onTranscriptReady={(transcriptText, meta) => {
              setText(transcriptText);
              setSourceName(meta.source_name || 'Voice Recording');
              setDocMetadata(meta);
            }}
            onError={onError}
          />

          <div style={{ textAlign: 'center', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            — OR UPLOAD AUDIO FILE —
          </div>

          <div
            className="dropzone-box"
            onClick={() => fileInputRef.current?.click()}
            style={{ padding: '20px' }}
          >
            <input
              type="file"
              ref={fileInputRef}
              accept=".wav,.mp3,.m4a,.ogg,.webm"
              style={{ display: 'none' }}
              onChange={(e) => handleFileUpload(e.target.files[0])}
            />
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--text-secondary)' }}>
              <UploadCloud size={18} />
              <span>Upload WAV, MP3, or M4A Audio</span>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'url' && (
        <form onSubmit={handleUrlSubmit} style={{ display: 'flex', gap: 10 }}>
          <input
            type="url"
            className="form-input"
            placeholder="Paste news or article link (e.g. https://en.wikipedia.org/wiki/...)"
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            required
          />
          <button type="submit" className="btn btn-primary" disabled={isLoading}>
            {isLoading ? <Loader2 size={16} className="spin" /> : <Globe size={16} />}
            Scrape
          </button>
        </form>
      )}

      {/* Loading Overlay State */}
      {isLoading && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', background: 'rgba(99, 102, 241, 0.1)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(99, 102, 241, 0.3)' }}>
          <Loader2 size={18} className="spin" style={{ color: 'var(--primary)' }} />
          <span style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--text-accent)' }}>
            Processing and standardizing input into normalized text...
          </span>
        </div>
      )}

      {/* Textarea for Direct Editing / Viewing Normalized Text */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <label style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
            Normalized Source Text {sourceName && <span style={{ color: 'var(--text-muted)' }}>({sourceName})</span>}
          </label>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              {wordCount} words | {charCount} chars
            </span>
            {text && (
              <button
                className="btn btn-secondary"
                style={{ padding: '3px 8px', fontSize: '0.75rem', height: 24 }}
                onClick={() => { setText(''); setSourceName('Direct Input'); }}
                title="Clear Text"
              >
                <Trash2 size={12} /> Clear
              </button>
            )}
          </div>
        </div>

        <textarea
          className="form-textarea"
          rows={11}
          placeholder="Paste or type text here, or upload a document/image/audio above to begin..."
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (activeTab === 'text') setSourceName('Direct Input');
          }}
          style={{ resize: 'vertical', fontFamily: 'var(--font-body)', fontSize: '0.92rem', lineHeight: 1.6 }}
        />
      </div>
    </div>
  );
}
