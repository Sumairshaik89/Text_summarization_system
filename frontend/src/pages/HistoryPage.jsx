import React, { useState, useEffect } from 'react';
import {
  History,
  Search,
  Trash2,
  FileText,
  Calendar,
  Clock,
  Percent,
  Download,
  FileDown,
  Loader2,
  AlertCircle
} from 'lucide-react';
import { getHistory, deleteHistoryItem, clearAllHistory, exportSummaryPdf, exportSummaryTxt } from '../services/api';

export default function HistoryPage() {
  const [historyItems, setHistoryItems] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [methodFilter, setMethodFilter] = useState('');
  const [errorMsg, setErrorMsg] = useState(null);
  const [selectedItem, setSelectedItem] = useState(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const params = {};
      if (searchTerm) params.search = searchTerm;
      if (methodFilter) params.method = methodFilter;
      const res = await getHistory(params);
      if (res.success) {
        setHistoryItems(res.items || []);
      }
    } catch (err) {
      setErrorMsg(err.message || 'Failed to fetch history from SQLite database.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [methodFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchHistory();
  };

  const handleDelete = async (id) => {
    if (!window.confirm(`Are you sure you want to delete history record #${id}?`)) return;
    try {
      await deleteHistoryItem(id);
      setHistoryItems((prev) => prev.filter((item) => item.id !== id));
      if (selectedItem?.id === id) setSelectedItem(null);
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const handleClearAll = async () => {
    if (!window.confirm('Are you sure you want to clear all history records from the database?')) return;
    try {
      await clearAllHistory();
      setHistoryItems([]);
      setSelectedItem(null);
    } catch (err) {
      alert('Clear history failed: ' + err.message);
    }
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Header and Search Filters */}
      <div className="glass-card" style={{ padding: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12, marginBottom: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ padding: 8, background: 'rgba(99, 102, 241, 0.15)', borderRadius: 'var(--radius-md)', color: 'var(--primary)' }}>
              <History size={22} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800 }}>Summarization History Archive</h2>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                Persistent SQLite record of past document summarizations & evaluation metrics
              </p>
            </div>
          </div>

          {historyItems.length > 0 && (
            <button
              className="btn btn-secondary"
              onClick={handleClearAll}
              style={{ color: '#fb7185', borderColor: 'rgba(244, 63, 94, 0.3)', fontSize: '0.82rem' }}
            >
              <Trash2 size={14} /> Clear All History
            </button>
          )}
        </div>

        {/* Search Bar & Filter */}
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: 240, position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              placeholder="Search by filename, summary text, or source content..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: 36 }}
            />
          </div>

          <select
            className="form-select"
            value={methodFilter}
            onChange={(e) => setMethodFilter(e.target.value)}
            style={{ width: 'auto', minWidth: 160 }}
          >
            <option value="">All Methods</option>
            <option value="extractive">Extractive</option>
            <option value="abstractive">Abstractive</option>
            <option value="hybrid">Hybrid</option>
          </select>

          <button type="submit" className="btn btn-primary">
            Search
          </button>
        </form>
      </div>

      {/* History Items Grid / List */}
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: 48, color: 'var(--text-muted)' }}>
          <Loader2 size={32} className="spin" style={{ margin: '0 auto 12px', color: 'var(--primary)' }} />
          <div>Loading history records from SQLite database...</div>
        </div>
      ) : errorMsg ? (
        <div style={{ padding: 20, background: 'rgba(244, 63, 94, 0.1)', border: '1px solid rgba(244, 63, 94, 0.3)', borderRadius: 'var(--radius-md)', color: '#fb7185' }}>
          <AlertCircle size={18} style={{ display: 'inline', marginRight: 8 }} />
          {errorMsg}
        </div>
      ) : historyItems.length === 0 ? (
        <div className="glass-card" style={{ padding: 48, textAlign: 'center', color: 'var(--text-muted)' }}>
          <History size={40} style={{ opacity: 0.3, margin: '0 auto 16px' }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
            No History Records Found
          </h3>
          <p style={{ fontSize: '0.85rem', marginTop: 6 }}>
            Generated summaries are automatically archived here with metadata and metrics.
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: selectedItem ? '1fr 1fr' : '1fr', gap: 20 }}>
          {/* History List Column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {historyItems.map((item) => {
              const dateStr = item.created_at ? new Date(item.created_at).toLocaleString() : 'Recent';
              const isSelected = selectedItem?.id === item.id;
              const reductionPct = item.original_word_count > 0
                ? Math.round((1 - item.summary_word_count / item.original_word_count) * 100)
                : 0;

              return (
                <div
                  key={item.id}
                  className="glass-card"
                  style={{
                    padding: 16,
                    cursor: 'pointer',
                    borderColor: isSelected ? 'var(--primary)' : 'var(--border-color)',
                    background: isSelected ? 'rgba(99, 102, 241, 0.08)' : 'var(--bg-card)',
                  }}
                  onClick={() => setSelectedItem(item)}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <span className="badge badge-indigo">#{item.id}</span>
                      <span style={{ fontWeight: 700, fontSize: '0.95rem' }}>{item.source_name || 'Direct Input'}</span>
                      <span className="badge badge-cyan">{item.input_type?.toUpperCase()}</span>
                      <span className="badge badge-emerald">{item.method?.toUpperCase()}</span>
                    </div>

                    <button
                      className="theme-toggle-btn"
                      style={{ width: 28, height: 28, color: '#fb7185' }}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(item.id);
                      }}
                      title="Delete Record"
                    >
                      <Trash2 size={13} />
                    </button>
                  </div>

                  <p style={{ fontSize: '0.86rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: 10 }}>
                    {item.summary_text?.slice(0, 160)}...
                  </p>

                  <div style={{ display: 'flex', alignItems: 'center', gap: 16, fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                      <Calendar size={13} /> {dateStr}
                    </span>
                    <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                      <FileText size={13} /> {item.summary_word_count} / {item.original_word_count} words
                    </span>
                    <span style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--accent-emerald)', fontWeight: 600 }}>
                      <Percent size={13} /> {reductionPct}% reduction
                    </span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Selected Item Detail Column */}
          {selectedItem && (
            <div className="glass-card animate-fade-in" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16, height: 'fit-content', position: 'sticky', top: 90 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <h3 style={{ fontSize: '1.15rem', fontWeight: 800 }}>{selectedItem.source_name}</h3>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    Archived on {new Date(selectedItem.created_at).toLocaleString()}
                  </span>
                </div>
                <div style={{ display: 'flex', gap: 6 }}>
                  <button
                    className="btn btn-secondary"
                    style={{ padding: '6px 10px', fontSize: '0.78rem' }}
                    onClick={() => exportSummaryTxt({
                      source_name: selectedItem.source_name,
                      input_type: selectedItem.input_type,
                      method: selectedItem.method,
                      summary_text: selectedItem.summary_text,
                      original_words: selectedItem.original_word_count,
                      summary_words: selectedItem.summary_word_count,
                    })}
                  >
                    <Download size={13} /> TXT
                  </button>

                  <button
                    className="btn btn-primary"
                    style={{ padding: '6px 12px', fontSize: '0.78rem' }}
                    onClick={() => exportSummaryPdf({
                      source_name: selectedItem.source_name,
                      input_type: selectedItem.input_type,
                      method: selectedItem.method,
                      summary_text: selectedItem.summary_text,
                      original_words: selectedItem.original_word_count,
                      summary_words: selectedItem.summary_word_count,
                      compression_ratio: selectedItem.compression_ratio,
                      processing_time_ms: selectedItem.processing_time_ms,
                    })}
                  >
                    <FileDown size={13} /> PDF Report
                  </button>
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>
                  SUMMARY CONTENT:
                </label>
                <div style={{
                  background: 'var(--bg-input)',
                  border: '1px solid var(--border-color)',
                  borderRadius: 'var(--radius-md)',
                  padding: 16,
                  marginTop: 6,
                  fontSize: '0.92rem',
                  lineHeight: 1.7,
                  color: 'var(--text-primary)',
                  maxHeight: 320,
                  overflowY: 'auto',
                }}>
                  {selectedItem.summary_text}
                </div>
              </div>

              <div className="stats-grid">
                <div className="stat-tile">
                  <span className="stat-label">Original Words</span>
                  <div className="stat-value">{selectedItem.original_word_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Summary Words</span>
                  <div className="stat-value">{selectedItem.summary_word_count}</div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Compression</span>
                  <div className="stat-value" style={{ color: 'var(--accent-emerald)' }}>
                    {((selectedItem.compression_ratio || 0) * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="stat-tile">
                  <span className="stat-label">Speed</span>
                  <div className="stat-value" style={{ color: 'var(--accent-amber)' }}>
                    {(selectedItem.processing_time_ms || 0).toFixed(0)}ms
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
