import React, { useState } from 'react';
import { Award, CheckCircle2, Calculator, Info, Loader2 } from 'lucide-react';
import { compareSummaries } from '../services/api';

export default function EvaluationCard({
  candidateSummary,
  evaluationData,
  onEvaluationUpdate,
  onError,
}) {
  const [referenceInput, setReferenceInput] = useState('');
  const [isEvaluating, setIsEvaluating] = useState(false);

  const handleComputeRouge = async () => {
    if (!referenceInput.trim()) {
      onError('Please enter a gold standard reference summary to compute ROUGE scores.');
      return;
    }
    if (!candidateSummary.trim()) {
      onError('Please generate a summary first before running ROUGE evaluation.');
      return;
    }

    setIsEvaluating(true);
    try {
      const res = await compareSummaries(candidateSummary, referenceInput.trim());
      if (res.success && res.evaluation) {
        onEvaluationUpdate(res.evaluation);
      }
    } catch (err) {
      onError(err.message || 'ROUGE calculation failed.');
    } finally {
      setIsEvaluating(false);
    }
  };

  const hasRef = evaluationData?.has_reference;

  return (
    <div className="glass-card" style={{ padding: 20, marginTop: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Award size={18} style={{ color: 'var(--accent-purple)' }} />
          <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>ROUGE Academic Evaluation</h3>
        </div>
        <span className="badge badge-indigo">ROUGE-1 | ROUGE-2 | ROUGE-L</span>
      </div>

      {/* Reference Summary Input */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 14 }}>
        <label style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
          Gold Reference Summary (for precision/recall evaluation):
        </label>
        <div style={{ display: 'flex', gap: 10 }}>
          <textarea
            className="form-textarea"
            rows={2}
            placeholder="Type or paste a ground-truth human reference summary to calculate exact ROUGE overlap..."
            value={referenceInput}
            onChange={(e) => setReferenceInput(e.target.value)}
            style={{ fontSize: '0.85rem' }}
          />
          <button
            className="btn btn-secondary"
            onClick={handleComputeRouge}
            disabled={isEvaluating}
            style={{ alignSelf: 'stretch', minWidth: 130 }}
          >
            {isEvaluating ? <Loader2 size={16} className="spin" /> : <Calculator size={16} />}
            Compute ROUGE
          </button>
        </div>
      </div>

      {/* ROUGE Metric Table */}
      {hasRef ? (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem', textAlign: 'left' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
                <th style={{ padding: '8px 10px' }}>Metric</th>
                <th style={{ padding: '8px 10px' }}>F1-Measure</th>
                <th style={{ padding: '8px 10px' }}>Precision</th>
                <th style={{ padding: '8px 10px' }}>Recall</th>
                <th style={{ padding: '8px 10px' }}>Evaluation Focus</th>
              </tr>
            </thead>
            <tbody>
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.04)' }}>
                <td style={{ padding: '8px 10px', fontWeight: 700, color: 'var(--text-accent)' }}>ROUGE-1</td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>
                  {(evaluationData.rouge_1_f1 || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_1_precision || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_1_recall || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
                  Unigram overlap (Informativeness)
                </td>
              </tr>
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.04)' }}>
                <td style={{ padding: '8px 10px', fontWeight: 700, color: 'var(--accent-cyan)' }}>ROUGE-2</td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>
                  {(evaluationData.rouge_2_f1 || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_2_precision || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_2_recall || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
                  Bigram overlap (Fluency & Phrasing)
                </td>
              </tr>
              <tr>
                <td style={{ padding: '8px 10px', fontWeight: 700, color: 'var(--accent-emerald)' }}>ROUGE-L</td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>
                  {(evaluationData.rouge_l_f1 || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_l_precision || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                  {(evaluationData.rouge_l_recall || 0).toFixed(4)}
                </td>
                <td style={{ padding: '8px 10px', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
                  Longest Common Subsequence (Sentence Flow)
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      ) : (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '10px 14px', background: 'var(--bg-input)', borderRadius: 'var(--radius-md)', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
          <Info size={16} />
          <span>
            ROUGE compares candidate summaries against a human-written gold standard. Provide a reference summary above to calculate unigram (ROUGE-1), bigram (ROUGE-2), and LCS (ROUGE-L) scores.
          </span>
        </div>
      )}
    </div>
  );
}
