import React from 'react';
import { Percent, FileText, Clock, Layers } from 'lucide-react';

export default function StatisticsCard({
  compressionRatio = 0,
  originalWords = 0,
  summaryWords = 0,
  processingTimeMs = 0,
  chunkCount = 1,
  method = 'extractive',
}) {
  const reductionPct = originalWords > 0
    ? Math.max(0, Math.round((1 - summaryWords / originalWords) * 100))
    : 0;

  return (
    <div className="stats-grid">
      <div className="stat-tile">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span className="stat-label">Reduction</span>
          <Percent size={14} style={{ color: 'var(--accent-emerald)' }} />
        </div>
        <div className="stat-value" style={{ color: 'var(--accent-emerald)' }}>
          {reductionPct}%
        </div>
        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          Ratio: {(compressionRatio * 100).toFixed(1)}%
        </span>
      </div>

      <div className="stat-tile">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span className="stat-label">Word Count</span>
          <FileText size={14} style={{ color: 'var(--primary)' }} />
        </div>
        <div className="stat-value">
          {summaryWords} <span style={{ fontSize: '0.85rem', fontWeight: 500, color: 'var(--text-muted)' }}>/ {originalWords}</span>
        </div>
        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          {originalWords - summaryWords} words condensed
        </span>
      </div>

      <div className="stat-tile">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span className="stat-label">Processing Time</span>
          <Clock size={14} style={{ color: 'var(--accent-amber)' }} />
        </div>
        <div className="stat-value" style={{ color: 'var(--accent-amber)' }}>
          {processingTimeMs.toFixed(1)} <span style={{ fontSize: '0.85rem', fontWeight: 500 }}>ms</span>
        </div>
        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          Engine: {method}
        </span>
      </div>

      <div className="stat-tile">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span className="stat-label">Document Chunks</span>
          <Layers size={14} style={{ color: 'var(--accent-cyan)' }} />
        </div>
        <div className="stat-value" style={{ color: 'var(--accent-cyan)' }}>
          {chunkCount}
        </div>
        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          {chunkCount > 1 ? 'Hierarchical Map-Reduce' : 'Single Pass'}
        </span>
      </div>
    </div>
  );
}
