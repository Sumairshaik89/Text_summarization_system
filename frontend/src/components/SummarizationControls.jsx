import React, { useState } from 'react';
import {
  Sparkles,
  Layers,
  Sliders,
  Check,
  ChevronDown,
  ChevronUp,
  Cpu,
  BrainCircuit,
  Wand2,
  FileSearch
} from 'lucide-react';

export default function SummarizationControls({
  method,
  setMethod,
  lengthPreset,
  setLengthPreset,
  customPercentage,
  setCustomPercentage,
  weights,
  setWeights,
  onSummarize,
  isLoading,
  onOpenInspector,
  hasAnalysisData,
}) {
  const [showAdvancedWeights, setShowAdvancedWeights] = useState(false);

  const handleWeightChange = (key, val) => {
    setWeights((prev) => ({
      ...prev,
      [key]: parseFloat(val),
    }));
  };

  return (
    <div className="glass-card" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
      <div>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>2. Summarization Engine & Settings</h2>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
          Configure the NLP algorithm, summary compression target, and feature weights
        </p>
      </div>

      {/* Method Selection Cards */}
      <div className="methods-grid">
        <div
          className={`method-card ${method === 'extractive' ? 'selected' : ''}`}
          onClick={() => setMethod('extractive')}
        >
          <div className="method-title">
            <Cpu size={18} style={{ color: 'var(--primary)' }} />
            <span>Extractive</span>
            {method === 'extractive' && <Check size={14} style={{ marginLeft: 'auto', color: 'var(--primary)' }} />}
          </div>
          <div className="method-desc">
            Multi-feature TF-IDF sentence scoring, ranking, and original order preservation.
          </div>
        </div>

        <div
          className={`method-card ${method === 'abstractive' ? 'selected' : ''}`}
          onClick={() => setMethod('abstractive')}
        >
          <div className="method-title">
            <BrainCircuit size={18} style={{ color: 'var(--accent-purple)' }} />
            <span>Abstractive</span>
            {method === 'abstractive' && <Check size={14} style={{ marginLeft: 'auto', color: 'var(--accent-purple)' }} />}
          </div>
          <div className="method-desc">
            Pretrained Hugging Face Transformer with sentence-aware Map-Reduce chunking.
          </div>
        </div>

        <div
          className={`method-card ${method === 'hybrid' ? 'selected' : ''}`}
          onClick={() => setMethod('hybrid')}
        >
          <div className="method-title">
            <Wand2 size={18} style={{ color: 'var(--accent-cyan)' }} />
            <span>Hybrid</span>
            {method === 'hybrid' && <Check size={14} style={{ marginLeft: 'auto', color: 'var(--accent-cyan)' }} />}
          </div>
          <div className="method-desc">
            Extractive salience pre-filter + Transformer neural natural language synthesis.
          </div>
        </div>
      </div>

      {/* Summary Length Presets */}
      <div>
        <label style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'block', marginBottom: 8 }}>
          Target Summary Length:
        </label>
        <div className="preset-chips">
          <button
            type="button"
            className={`preset-chip ${lengthPreset === 'short' ? 'active' : ''}`}
            onClick={() => setLengthPreset('short')}
          >
            Short (~15%)
          </button>
          <button
            type="button"
            className={`preset-chip ${lengthPreset === 'medium' ? 'active' : ''}`}
            onClick={() => setLengthPreset('medium')}
          >
            Medium (~25%)
          </button>
          <button
            type="button"
            className={`preset-chip ${lengthPreset === 'long' ? 'active' : ''}`}
            onClick={() => setLengthPreset('long')}
          >
            Detailed (~40%)
          </button>
          <button
            type="button"
            className={`preset-chip ${lengthPreset === 'custom' ? 'active' : ''}`}
            onClick={() => setLengthPreset('custom')}
          >
            Custom Percentage
          </button>
        </div>

        {lengthPreset === 'custom' && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '10px 14px', background: 'var(--bg-input)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
            <span style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>5%</span>
            <input
              type="range"
              min="5"
              max="80"
              step="5"
              value={customPercentage}
              onChange={(e) => setCustomPercentage(Number(e.target.value))}
              style={{ flex: 1, accentColor: 'var(--primary)' }}
            />
            <span style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>80%</span>
            <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--text-accent)', minWidth: 44 }}>
              {customPercentage}%
            </span>
          </div>
        )}
      </div>

      {/* Collapsible Advanced Feature Weights (For Extractive Mode) */}
      {method === 'extractive' && (
        <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: 12 }}>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ width: '100%', justifyContent: 'space-between', padding: '8px 12px', fontSize: '0.82rem' }}
            onClick={() => setShowAdvancedWeights(!showAdvancedWeights)}
          >
            <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <Sliders size={14} />
              Advanced Sentence Feature Weights (Viva Math Tuning)
            </span>
            {showAdvancedWeights ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>

          {showAdvancedWeights && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 12, padding: 14, background: 'var(--bg-input)', borderRadius: 'var(--radius-md)' }}>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: 4 }}>
                Formula: Score = (w1*TFIDF) + (w2*Position) + (w3*Keywords) + (w4*Length) + (w5*Title)
              </div>

              {[
                { key: 'weight_tfidf', label: 'TF-IDF Word Weight', val: weights.weight_tfidf },
                { key: 'weight_position', label: 'Sentence Position Heuristic', val: weights.weight_position },
                { key: 'weight_keyword', label: 'Keyword Frequency Overlap', val: weights.weight_keyword },
                { key: 'weight_length', label: 'Optimal Length Gaussian Weight', val: weights.weight_length },
                { key: 'weight_title', label: 'Title / Premise Cosine Sim', val: weights.weight_title },
              ].map(({ key, label, val }) => (
                <div key={key} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{label}</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <input
                      type="range"
                      min="0.0"
                      max="1.0"
                      step="0.05"
                      value={val}
                      onChange={(e) => handleWeightChange(key, e.target.value)}
                      style={{ width: 90, accentColor: 'var(--primary)' }}
                    />
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', width: 34, textAlign: 'right' }}>
                      {val.toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Action Buttons */}
      <div style={{ display: 'flex', gap: 12, marginTop: 8 }}>
        <button
          className="btn btn-primary"
          style={{ flex: 1, padding: '14px 20px', fontSize: '1rem' }}
          onClick={onSummarize}
          disabled={isLoading}
        >
          {isLoading ? (
            <>
              <Sparkles size={18} className="spin" />
              Running NLP Pipeline...
            </>
          ) : (
            <>
              <Sparkles size={18} />
              Generate Summary
            </>
          )}
        </button>

        {hasAnalysisData && (
          <button
            className="btn btn-secondary"
            onClick={onOpenInspector}
            title="Open Deep NLP Pipeline Step-by-Step Inspector"
            style={{ padding: '0 16px', borderColor: 'var(--primary)', color: 'var(--text-accent)' }}
          >
            <FileSearch size={18} />
            Inspect NLP Pipeline
          </button>
        )}
      </div>
    </div>
  );
}
