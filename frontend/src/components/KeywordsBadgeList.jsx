import React from 'react';
import { Tag, Sparkles } from 'lucide-react';

export default function KeywordsBadgeList({ keywords = [] }) {
  if (!keywords || keywords.length === 0) return null;

  return (
    <div style={{ marginTop: 14 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8 }}>
        <Tag size={15} style={{ color: 'var(--accent-cyan)' }} />
        <span style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
          Extracted NLP Keywords & Topics (TF-IDF Ranked):
        </span>
      </div>

      <div className="keywords-container">
        {keywords.map((kw, idx) => (
          <span key={idx} className="keyword-chip">
            <Sparkles size={12} style={{ opacity: 0.7 }} />
            <span>{kw.keyword}</span>
            <span className="keyword-weight" title={`TF-IDF Score: ${kw.score} | Frequency: ${kw.frequency}`}>
              {kw.score ? kw.score.toFixed(2) : 'TF-IDF'}
            </span>
          </span>
        ))}
      </div>
    </div>
  );
}
