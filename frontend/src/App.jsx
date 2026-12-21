import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import HistoryPage from './pages/HistoryPage';
import AcademicGuidePage from './pages/AcademicGuidePage';
import { checkHealth } from './services/api';
import './App.css';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [theme, setTheme] = useState(() => localStorage.getItem('nlp_theme') || 'dark');
  const [healthStatus, setHealthStatus] = useState(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('nlp_theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const data = await checkHealth();
        setHealthStatus(data);
      } catch (err) {
        setHealthStatus({ status: 'offline' });
      }
    };
    fetchHealth();
    const interval = setInterval(fetchHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        theme={theme}
        toggleTheme={toggleTheme}
        healthStatus={healthStatus}
      />

      <main className="main-content">
        {activePage === 'dashboard' && <Dashboard />}
        {activePage === 'history' && <HistoryPage />}
        {activePage === 'viva' && <AcademicGuidePage />}
      </main>

      <footer style={{
        marginTop: 'auto',
        padding: '20px 24px',
        textAlign: 'center',
        borderTop: '1px solid var(--border-color)',
        fontSize: '0.82rem',
        color: 'var(--text-muted)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, flexWrap: 'wrap' }}>
          <span>Natural Language Processing (NLP) Academic System</span>
          <span>•</span>
          <span>5th Semester Course Project</span>
          <span>•</span>
          <span style={{ color: 'var(--text-accent)' }}>Extractive, Abstractive & Hybrid Engines</span>
        </div>
      </footer>
    </div>
  );
}
