import React from 'react';
import { Sparkles, History, BookOpen, Sun, Moon, Cpu, CheckCircle2, AlertCircle } from 'lucide-react';

export default function Navbar({ activePage, setActivePage, theme, toggleTheme, healthStatus }) {
  const isOnline = healthStatus?.status === 'healthy';

  return (
    <header className="navbar">
      <div className="nav-brand" onClick={() => setActivePage('dashboard')}>
        <div className="nav-logo-icon">
          <Sparkles size={22} />
        </div>
        <div>
          <div className="nav-title gradient-text">NLP Summarizer</div>
          <div className="nav-subtitle">Academic Multi-Input System</div>
        </div>
      </div>

      <nav className="nav-links">
        <button
          className={`nav-tab-btn ${activePage === 'dashboard' ? 'active' : ''}`}
          onClick={() => setActivePage('dashboard')}
        >
          <Cpu size={16} />
          Workspace
        </button>

        <button
          className={`nav-tab-btn ${activePage === 'history' ? 'active' : ''}`}
          onClick={() => setActivePage('history')}
        >
          <History size={16} />
          History
        </button>

        <button
          className={`nav-tab-btn ${activePage === 'viva' ? 'active' : ''}`}
          onClick={() => setActivePage('viva')}
        >
          <BookOpen size={16} />
          Academic Guide & Viva
        </button>
      </nav>

      <div className="nav-actions">
        {/* Backend Status Indicator */}
        <div className="badge" style={{
          background: isOnline ? 'rgba(16, 185, 129, 0.12)' : 'rgba(244, 63, 94, 0.12)',
          color: isOnline ? '#34d399' : '#fb7185',
          border: `1px solid ${isOnline ? 'rgba(16, 185, 129, 0.3)' : 'rgba(244, 63, 94, 0.3)'}`,
          gap: 6
        }}>
          {isOnline ? (
            <>
              <span className="status-dot"></span>
              <span>Backend Ready</span>
            </>
          ) : (
            <>
              <AlertCircle size={14} />
              <span>Backend Offline</span>
            </>
          )}
        </div>

        {/* Theme Toggle */}
        <button
          className="theme-toggle-btn"
          onClick={toggleTheme}
          title={`Switch to ${theme === 'dark' ? 'Light' : 'Dark'} Mode`}
        >
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
        </button>
      </div>
    </header>
  );
}
