import React, { useState } from 'react';
import {
  X,
  FileSearch,
  CheckCircle2,
  Scissors,
  Split,
  Tag,
  Hash,
  Award,
  Layers,
  BarChart2
} from 'lucide-react';

export default function NLPInspectorModal({ isOpen, onClose, analysisData }) {
  const [activeStep, setActiveStep] = useState('sentences');

  if (!isOpen || !analysisData) return null;

  const {
    original_char_count,
    cleaned_char_count,
    sentences_count,
    tokens_count,
    unique_tokens_count,
    stopwords_removed_count,
    sample_cleaned_tokens = [],
    sample_stopwords_removed = [],
    stem_lemma_comparisons = [],
    top_keywords = [],
    sentence_scores = [],
    vocabulary_preview = [],
  } = analysisData;

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ padding: 8, background: 'rgba(99, 102, 241, 0.15)', borderRadius: 'var(--radius-md)', color: 'var(--primary)' }}>
              <FileSearch size={22} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.2rem', fontWeight: 800 }}>NLP Preprocessing & Algorithm Inspector</h2>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Step-by-step academic pipeline breakdown for presentation & viva examination
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="theme-toggle-btn"
            style={{ width: 32, height: 32 }}
          >
            <X size={16} />
          </button>
        </div>

        {/* Step Tabs Navigation */}
        <div style={{ display: 'flex', borderBottom: '1px solid var(--border-color)', background: 'var(--bg-input)', overflowX: 'auto' }}>
          {[
            { id: 'sentences', label: '1. Segmentation', count: sentences_count },
            { id: 'tokens', label: '2. Tokens & Stopwords', count: tokens_count },
            { id: 'morphology', label: '3. Lemmas vs Stems', count: stem_lemma_comparisons.length },
            { id: 'tfidf', label: '4. TF-IDF & Keywords', count: top_keywords.length },
            { id: 'scoring', label: '5. Sentence Ranking', count: sentence_scores.length },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveStep(tab.id)}
              style={{
                padding: '12px 18px',
                border: 'none',
                background: activeStep === tab.id ? 'var(--bg-card)' : 'transparent',
                color: activeStep === tab.id ? 'var(--text-accent)' : 'var(--text-secondary)',
                fontWeight: 600,
                fontSize: '0.86rem',
                cursor: 'pointer',
                borderBottom: activeStep === tab.id ? '2px solid var(--primary)' : '2px solid transparent',
                display: 'flex',
                alignItems: 'center',
                gap: 6,
                whiteSpace: 'nowrap',
                transition: 'all 0.2s ease',
              }}
            >
              <span>{tab.label}</span>
              {tab.count !== undefined && (
                <span style={{ fontSize: '0.72rem', background: 'rgba(255,255,255,0.08)', padding: '2px 6px', borderRadius: 'var(--radius-full)' }}>
                  {tab.count}
                </span>
              )}
            </button>
          ))}
        </div>

        {/* Modal Body */}
        <div className="modal-body">
          {/* STEP 1: SEGMENTATION */}
          {activeStep === 'sentences' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div className="stats-grid">
                <div className="stat-tile">
                  <span className="stat-label">Original Chars</span>
                  <div className="stat-value">{original_char_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Cleaned Chars</span>
                  <div className="stat-value">{cleaned_char_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Sentences Extracted</span>
                  <div className="stat-value" style={{ color: 'var(--primary)' }}>{sentences_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Boundary Engine</span>
                  <div className="stat-value" style={{ fontSize: '1rem', color: 'var(--accent-emerald)' }}>NLTK + Regex</div>
                </div>
              </div>

              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: 10 }}>Segmented Sentences (Chronological Order):</h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {sentence_scores.map((s, i) => (
                    <div
                      key={i}
                      style={{
                        padding: 12,
                        borderRadius: 'var(--radius-md)',
                        background: s.selected ? 'rgba(99, 102, 241, 0.12)' : 'var(--bg-input)',
                        border: `1px solid ${s.selected ? 'rgba(99, 102, 241, 0.4)' : 'var(--border-color)'}`,
                        display: 'flex',
                        gap: 12,
                        alignItems: 'flex-start',
                      }}
                    >
                      <span className="badge badge-indigo" style={{ minWidth: 26, justifyContent: 'center' }}>
                        #{i + 1}
                      </span>
                      <div style={{ flex: 1, fontSize: '0.88rem', lineHeight: 1.5 }}>
                        {s.text}
                      </div>
                      {s.selected && (
                        <span className="badge badge-emerald">
                          Selected in Summary
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* STEP 2: TOKENS & STOPWORDS */}
          {activeStep === 'tokens' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div className="stats-grid">
                <div className="stat-tile">
                  <span className="stat-label">Total Word Tokens</span>
                  <div className="stat-value">{tokens_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Unique Vocabulary</span>
                  <div className="stat-value">{unique_tokens_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Stopwords Filtered</span>
                  <div className="stat-value" style={{ color: 'var(--accent-rose)' }}>{stopwords_removed_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Stopword Filter %</span>
                  <div className="stat-value" style={{ color: 'var(--accent-amber)' }}>
                    {tokens_count > 0 ? ((stopwords_removed_count / tokens_count) * 100).toFixed(1) : 0}%
                  </div>
                </div>
              </div>

              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: 8 }}>Sample Filtered Stopwords:</h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {sample_stopwords_removed.map((sw, i) => (
                    <span key={i} className="badge badge-amber" style={{ opacity: 0.85 }}>
                      {sw}
                    </span>
                  ))}
                </div>
              </div>

              <div style={{ marginTop: 12 }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: 8 }}>Sample Content Tokens (Cleaned & Stopwords Removed):</h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {sample_cleaned_tokens.map((tk, i) => (
                    <span key={i} className="badge badge-indigo">
                      {tk}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* STEP 3: MORPHOLOGY (LEMMAS VS STEMS) */}
          {activeStep === 'morphology' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
                This table compares <strong>WordNet POS-tagged Lemmatization</strong> with <strong>Porter Stemming</strong> to demonstrate lexical vs heuristic suffix reduction for the viva examination.
              </div>

              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.86rem', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
                      <th style={{ padding: '8px 10px' }}>Original Token</th>
                      <th style={{ padding: '8px 10px' }}>POS Tag</th>
                      <th style={{ padding: '8px 10px', color: 'var(--text-accent)' }}>WordNet Lemma (Dictionary)</th>
                      <th style={{ padding: '8px 10px', color: 'var(--accent-amber)' }}>Porter Stem (Rule Suffix)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {stem_lemma_comparisons.map((c, i) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.04)' }}>
                        <td style={{ padding: '8px 10px', fontWeight: 600 }}>{c.token}</td>
                        <td style={{ padding: '8px 10px' }}>
                          <span className="badge" style={{ background: 'rgba(255,255,255,0.06)', fontFamily: 'var(--font-mono)' }}>
                            {c.pos_tag || 'UNK'}
                          </span>
                        </td>
                        <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', color: 'var(--text-accent)', fontWeight: 600 }}>
                          {c.lemma}
                        </td>
                        <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', color: 'var(--accent-amber)' }}>
                          {c.stem}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* STEP 4: TF-IDF & KEYWORDS */}
          {activeStep === 'tfidf' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: 8 }}>Top Extracted Keywords & TF-IDF Weights:</h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  {top_keywords.map((kw, i) => (
                    <span key={i} className="keyword-chip" style={{ fontSize: '0.86rem', padding: '6px 14px' }}>
                      <strong>{kw.keyword}</strong>
                      <span className="keyword-weight">TF-IDF: {kw.score.toFixed(4)} | Freq: {kw.frequency}</span>
                    </span>
                  ))}
                </div>
              </div>

              {vocabulary_preview.length > 0 && (
                <div style={{ marginTop: 14 }}>
                  <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: 8 }}>Document Vocabulary Frequency Distribution:</h4>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: 8 }}>
                    {vocabulary_preview.map((v, i) => (
                      <div
                        key={i}
                        style={{
                          padding: '8px 12px',
                          background: 'var(--bg-input)',
                          borderRadius: 'var(--radius-sm)',
                          border: '1px solid var(--border-color)',
                          display: 'flex',
                          justifyContent: 'space-between',
                          fontSize: '0.82rem',
                        }}
                      >
                        <span style={{ fontWeight: 600 }}>{v.term}</span>
                        <span style={{ color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{v.count}x</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* STEP 5: SENTENCE RANKING & SCORES */}
          {activeStep === 'scoring' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
                Sentence Scoring Formula: <code style={{ color: 'var(--text-accent)' }}>Score = 0.40(TF-IDF) + 0.20(Position) + 0.20(Keywords) + 0.10(Length) + 0.10(Title)</code>
              </div>

              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.84rem', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
                      <th style={{ padding: '8px 8px' }}>#</th>
                      <th style={{ padding: '8px 8px' }}>Rank</th>
                      <th style={{ padding: '8px 8px' }}>Total Score</th>
                      <th style={{ padding: '8px 8px' }}>TF-IDF</th>
                      <th style={{ padding: '8px 8px' }}>Position</th>
                      <th style={{ padding: '8px 8px' }}>Keywords</th>
                      <th style={{ padding: '8px 8px' }}>Length</th>
                      <th style={{ padding: '8px 8px' }}>Title</th>
                      <th style={{ padding: '8px 8px' }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sentence_scores.map((s, i) => (
                      <tr
                        key={i}
                        style={{
                          borderBottom: '1px solid rgba(255, 255, 255, 0.04)',
                          background: s.selected ? 'rgba(99, 102, 241, 0.08)' : 'transparent',
                        }}
                      >
                        <td style={{ padding: '8px 8px', fontWeight: 600 }}>{i + 1}</td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>
                          <span className="badge badge-indigo">Rank {s.rank || '-'}</span>
                        </td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)', fontWeight: 800, color: s.selected ? 'var(--accent-emerald)' : 'var(--text-primary)' }}>
                          {s.total_score.toFixed(4)}
                        </td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>{s.tfidf_score.toFixed(2)}</td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>{s.position_score.toFixed(2)}</td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>{s.keyword_score.toFixed(2)}</td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>{s.length_score.toFixed(2)}</td>
                        <td style={{ padding: '8px 8px', fontFamily: 'var(--font-mono)' }}>{s.title_score.toFixed(2)}</td>
                        <td style={{ padding: '8px 8px' }}>
                          {s.selected ? (
                            <span className="badge badge-emerald">Selected</span>
                          ) : (
                            <span style={{ color: 'var(--text-muted)', fontSize: '0.76rem' }}>Omitted</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="modal-footer">
          <button className="btn btn-secondary" onClick={onClose}>
            Close Inspector
          </button>
        </div>
      </div>
    </div>
  );
}
