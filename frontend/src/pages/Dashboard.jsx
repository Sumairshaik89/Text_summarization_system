import React, { useState } from 'react';
import InputSection from '../components/InputSection';
import SummarizationControls from '../components/SummarizationControls';
import SummaryResult from '../components/SummaryResult';
import NLPInspectorModal from '../components/NLPInspectorModal';
import { summarizeText } from '../services/api';
import { AlertCircle, X } from 'lucide-react';

export default function Dashboard() {
  const [text, setText] = useState('');
  const [inputType, setInputType] = useState('text');
  const [sourceName, setSourceName] = useState('Direct Input');
  const [docMetadata, setDocMetadata] = useState({});

  const [method, setMethod] = useState('extractive');
  const [lengthPreset, setLengthPreset] = useState('medium');
  const [customPercentage, setCustomPercentage] = useState(25.0);

  const [weights, setWeights] = useState({
    weight_tfidf: 0.40,
    weight_position: 0.20,
    weight_keyword: 0.20,
    weight_length: 0.10,
    weight_title: 0.10,
  });

  const [isLoading, setIsLoading] = useState(false);
  const [summaryResponse, setSummaryResponse] = useState(null);
  const [errorBanner, setErrorBanner] = useState(null);
  const [isInspectorOpen, setIsInspectorOpen] = useState(false);

  const handleSummarize = async () => {
    if (!text || text.trim().length < 10) {
      setErrorBanner('Please provide at least 10 characters of text to summarize.');
      return;
    }

    setErrorBanner(null);
    setIsLoading(true);

    try {
      const payload = {
        text: text.trim(),
        input_type: inputType,
        source_name: sourceName || 'Direct Input',
        method: method,
        length_preset: lengthPreset,
        custom_percentage: customPercentage,
        weight_tfidf: weights.weight_tfidf,
        weight_position: weights.weight_position,
        weight_keyword: weights.weight_keyword,
        weight_length: weights.weight_length,
        weight_title: weights.weight_title,
        reference_summary: docMetadata?.referenceSummary || null,
        include_nlp_analysis: true,
      };

      const res = await summarizeText(payload);
      if (res.success) {
        setSummaryResponse(res);
      } else {
        setErrorBanner(res.message || 'Summarization failed.');
      }
    } catch (err) {
      setErrorBanner(err.message || 'Error occurred while communicating with the backend summarization service.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Error Banner Alert */}
      {errorBanner && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '14px 18px',
          background: 'rgba(244, 63, 94, 0.15)',
          border: '1px solid rgba(244, 63, 94, 0.4)',
          borderRadius: 'var(--radius-md)',
          color: '#fb7185',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <AlertCircle size={20} />
            <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>{errorBanner}</span>
          </div>
          <button
            onClick={() => setErrorBanner(null)}
            style={{ background: 'transparent', border: 'none', color: '#fb7185', cursor: 'pointer' }}
          >
            <X size={18} />
          </button>
        </div>
      )}

      {/* 2-Column Dashboard Grid */}
      <div className="dashboard-grid">
        {/* Left Column: Input Selection */}
        <InputSection
          text={text}
          setText={setText}
          inputType={inputType}
          setInputType={setInputType}
          sourceName={sourceName}
          setSourceName={setSourceName}
          docMetadata={docMetadata}
          setDocMetadata={setDocMetadata}
          onError={(msg) => setErrorBanner(msg)}
        />

        {/* Right Column: Engine Controls & Live Summary Result */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          <SummarizationControls
            method={method}
            setMethod={setMethod}
            lengthPreset={lengthPreset}
            setLengthPreset={setLengthPreset}
            customPercentage={customPercentage}
            setCustomPercentage={setCustomPercentage}
            weights={weights}
            setWeights={setWeights}
            onSummarize={handleSummarize}
            isLoading={isLoading}
            onOpenInspector={() => setIsInspectorOpen(true)}
            hasAnalysisData={Boolean(summaryResponse?.nlp_analysis)}
          />

          <SummaryResult
            summaryResponse={summaryResponse}
            originalText={text}
            sourceName={sourceName}
            method={method}
            onEvaluationUpdate={(newEval) => {
              setSummaryResponse((prev) => ({
                ...prev,
                evaluation: newEval,
              }));
            }}
            onError={(msg) => setErrorBanner(msg)}
          />
        </div>
      </div>

      {/* NLP Step-by-Step Educational Inspector Modal */}
      <NLPInspectorModal
        isOpen={isInspectorOpen}
        onClose={() => setIsInspectorOpen(false)}
        analysisData={summaryResponse?.nlp_analysis}
      />
    </div>
  );
}
