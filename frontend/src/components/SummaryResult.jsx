import React, { useState } from 'react';
import {
  Copy,
  Check,
  Download,
  FileDown,
  Sparkles,
  Columns,
  Maximize2,
  FileText
} from 'lucide-react';
import { exportSummaryTxt, exportSummaryPdf } from '../services/api';
import StatisticsCard from './StatisticsCard';
import KeywordsBadgeList from './KeywordsBadgeList';
import EvaluationCard from './EvaluationCard';

export default function SummaryResult({
  summaryResponse,
  originalText,
  sourceName,
  method,
  onEvaluationUpdate,
  onError,
}) {
  const [copied, setCopied] = useState(false);
  const [viewMode, setViewMode] = useState('summary'); // 'summary' or 'split'
  const [isExporting, setIsExporting] = useState(false);

  if (!summaryResponse || !summaryResponse.summary_text) {
    return (
      <div className="glass-card" style={{ padding: 48, textAlign: 'center', color: 'var(--text-muted)' }}>
        <Sparkles size={40} style={{ opacity: 0.3, margin: '0 auto 16px' }} />
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
          Summary Result Workspace
        </h3>
        <p style={{ fontSize: '0.86rem', maxWidth: 420, margin: '8px auto 0' }}>
          Select your input format, choose a summarization engine, and click "Generate Summary" to view results and statistics.
        </p>
      </div>
    );
  }

  const {
    summary_text,
    original_word_count,
    summary_word_count,
    compression_ratio,
    processing_time_ms,
    chunk_count,
    keywords,
    evaluation,
  } = summaryResponse;

  const handleCopy = () => {
    navigator.clipboard.writeText(summary_text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExportTxt = async () => {
    setIsExporting(true);
    try {
      await exportSummaryTxt({
        source_name: sourceName || 'Direct Input',
        input_type: summaryResponse.input_type || 'text',
        method: summaryResponse.method || method,
        original_text: originalText,
        summary_text: summary_text,
        original_words: original_word_count,
        summary_words: summary_word_count,
        compression_ratio: compression_ratio,
        processing_time_ms: processing_time_ms,
        keywords: keywords,
      });
    } catch (err) {
      onError('TXT export failed: ' + err.message);
    } finally {
      setIsExporting(false);
    }
  };

  const handleExportPdf = async () => {
    setIsExporting(true);
    try {
      await exportSummaryPdf({
        source_name: sourceName || 'Direct Input',
        input_type: summaryResponse.input_type || 'text',
        method: summaryResponse.method || method,
        original_text: originalText,
        summary_text: summary_text,
        original_words: original_word_count,
        summary_words: summary_word_count,
        compression_ratio: compression_ratio,
        processing_time_ms: processing_time_ms,
        keywords: keywords,
        evaluation: evaluation,
      });
    } catch (err) {
      onError('PDF export failed: ' + err.message);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="glass-card animate-fade-in" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* Result Card Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>Summary Result</h2>
            <span className="badge badge-emerald">
              {method.toUpperCase()}
            </span>
          </div>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            Condensed from {sourceName || 'Source Document'}
          </p>
        </div>

        {/* View mode toggle & action buttons */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
          <button
            className={`btn btn-secondary ${viewMode === 'split' ? 'active' : ''}`}
            onClick={() => setViewMode(viewMode === 'split' ? 'summary' : 'split')}
            style={{ padding: '6px 12px', fontSize: '0.82rem' }}
          >
            <Columns size={14} />
            {viewMode === 'split' ? 'Summary Only' : 'Compare Split View'}
          </button>

          <button
            className="btn btn-secondary"
            onClick={handleCopy}
            style={{ padding: '6px 12px', fontSize: '0.82rem' }}
          >
            {copied ? <Check size={14} style={{ color: 'var(--accent-emerald)' }} /> : <Copy size={14} />}
            {copied ? 'Copied!' : 'Copy'}
          </button>

          <button
            className="btn btn-secondary"
            onClick={handleExportTxt}
            disabled={isExporting}
            style={{ padding: '6px 12px', fontSize: '0.82rem' }}
          >
            <Download size={14} />
            TXT
          </button>

          <button
            className="btn btn-primary"
            onClick={handleExportPdf}
            disabled={isExporting}
            style={{ padding: '6px 14px', fontSize: '0.82rem' }}
          >
            <FileDown size={14} />
            Download PDF Report
          </button>
        </div>
      </div>

      {/* Main Text Content (Summary or Split View) */}
      {viewMode === 'split' ? (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
          {/* Original Text Pane */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>
              ORIGINAL SOURCE ({original_word_count} words):
            </div>
            <div
              style={{
                background: 'var(--bg-input)',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius-md)',
                padding: 16,
                maxHeight: 380,
                overflowY: 'auto',
                fontSize: '0.88rem',
                lineHeight: 1.6,
                whiteSpace: 'pre-wrap',
                color: 'var(--text-secondary)',
              }}
            >
              {originalText}
            </div>
          </div>

          {/* Generated Summary Pane */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-accent)' }}>
              GENERATED SUMMARY ({summary_word_count} words):
            </div>
            <div
              style={{
                background: 'rgba(99, 102, 241, 0.06)',
                border: '1px solid rgba(99, 102, 241, 0.25)',
                borderRadius: 'var(--radius-md)',
                padding: 16,
                maxHeight: 380,
                overflowY: 'auto',
                fontSize: '0.94rem',
                lineHeight: 1.7,
                whiteSpace: 'pre-wrap',
                color: 'var(--text-primary)',
              }}
            >
              {summary_text}
            </div>
          </div>
        </div>
      ) : (
        <div
          style={{
            background: 'var(--bg-input)',
            border: '1px solid var(--border-color)',
            borderRadius: 'var(--radius-md)',
            padding: 20,
            fontSize: '1rem',
            lineHeight: 1.75,
            whiteSpace: 'pre-wrap',
            color: 'var(--text-primary)',
          }}
        >
          {summary_text}
        </div>
      )}

      {/* Statistics Tiles */}
      <StatisticsCard
        compressionRatio={compression_ratio}
        originalWords={original_word_count}
        summaryWords={summary_word_count}
        processingTimeMs={processing_time_ms}
        chunkCount={chunk_count}
        method={method}
      />

      {/* Extracted Keywords */}
      <KeywordsBadgeList keywords={keywords} />

      {/* ROUGE Evaluation Card */}
      <EvaluationCard
        candidateSummary={summary_text}
        evaluationData={evaluation}
        onEvaluationUpdate={onEvaluationUpdate}
        onError={onError}
      />
    </div>
  );
}
