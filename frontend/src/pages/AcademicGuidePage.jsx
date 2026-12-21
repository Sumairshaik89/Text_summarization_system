import React, { useState } from 'react';
import {
  BookOpen,
  Search,
  ChevronDown,
  ChevronUp,
  Cpu,
  Layers,
  Sparkles,
  Award,
  BrainCircuit,
  FileSearch,
  Code
} from 'lucide-react';

const VIVA_QA = [
  {
    category: 'Core NLP',
    question: 'What is Natural Language Processing (NLP)?',
    answer: 'Natural Language Processing is an interdisciplinary field of computer science, artificial intelligence, and computational linguistics concerned with giving computers the capability to process, understand, interpret, and generate human language in a semantically meaningful way.',
  },
  {
    category: 'Core NLP',
    question: 'What is the difference between Extractive and Abstractive Summarization?',
    answer: 'Extractive summarization selects the most salient, informative sentences directly from the source text and concatenates them verbatim (intelligent content filter). Abstractive summarization generates novel sentences and paraphrases using sequence-to-sequence neural architectures (like Transformers) to mimic human synthesis.',
  },
  {
    category: 'Preprocessing',
    question: 'What is Sentence Segmentation and why is abbreviation protection necessary?',
    answer: 'Sentence segmentation splits text into distinct sentences. Splitting blindly on periods fails on abbreviations (Dr., Prof., U.S., e.g., i.e.) and decimal numbers (3.14). Our pipeline uses regex protection guards combined with NLTK sent_tokenize to preserve boundary integrity.',
  },
  {
    category: 'Preprocessing',
    question: 'What is the difference between Stemming and Lemmatization?',
    answer: 'Stemming (e.g., Porter Stemmer) is a fast, heuristic algorithm that chops off common suffixes, often producing non-dictionary stems (e.g., "studies" -> "studi"). Lemmatization utilizes a lexical database (WordNet) and Part-of-Speech (POS) tags to reduce words to their true grammatical dictionary base form (lemma) (e.g., "studies" -> "study", "better" -> "good").',
  },
  {
    category: 'Preprocessing',
    question: 'Why do we remove Stopwords during feature extraction?',
    answer: 'Stopwords ("the", "is", "at", "and") carry grammatical structure but low semantic topic information. Removing them prevents them from dominating TF-IDF weights and term frequency counts. In our architecture, stopwords are filtered for feature computation while original sentences are preserved for output display.',
  },
  {
    category: 'Extractive & TF-IDF',
    question: 'What is TF-IDF and what does it measure?',
    answer: 'TF-IDF (Term Frequency-Inverse Document Frequency) measures how important a word is to a specific sentence within a document corpus. TF measures local word frequency, while IDF penalizes words that appear everywhere across all sentences. Words with high TF-IDF are unique, topic-defining keywords.',
  },
  {
    category: 'Extractive & TF-IDF',
    question: 'How does our Extractive Summarizer score and rank sentences?',
    answer: 'We implement a configurable 5-feature composite scoring formula: Score = 0.40(TF-IDF word weight sum) + 0.20(Position lead heuristic) + 0.20(Keyword frequency overlap) + 0.10(Optimal length Gaussian bell-curve) + 0.10(Title cosine similarity). Top K sentences are selected and restored to original reading order.',
  },
  {
    category: 'Transformers & Deep Learning',
    question: 'What is a Transformer and why is DistilBART used?',
    answer: 'Transformers use Self-Attention to process all sequence tokens simultaneously in parallel, capturing long-range contextual relationships far better than RNNs. DistilBART (sshleifer/distilbart-cnn-12-6) is a distilled Seq2Seq model that retains >95% of full BART summarization capability while running smoothly on CPU on a student laptop.',
  },
  {
    category: 'Chunking & Long Documents',
    question: 'How does the system handle documents that exceed Transformer token limits?',
    answer: 'We implement Sentence-Aware Sliding Window Chunking with a Map-Reduce hierarchical workflow. Long documents are split into sentence-bounded chunks (800 tokens with 100 token overlap), each chunk is summarized independently, intermediate summaries are combined, and recursively reduced if necessary.',
  },
  {
    category: 'Evaluation & Metrics',
    question: 'What do ROUGE-1, ROUGE-2, and ROUGE-L evaluate?',
    answer: 'ROUGE measures n-gram overlap between a generated summary and a human reference: ROUGE-1 evaluates unigram overlap (content informativeness), ROUGE-2 evaluates bigram overlap (phrase fluency), and ROUGE-L evaluates Longest Common Subsequence (sentence structure and word ordering).',
  },
  {
    category: 'Architecture',
    question: 'What is the Unified Text Normalization architectural principle?',
    answer: 'Rather than creating isolated algorithms for each file type, every input format (PDF, DOCX, Images/OCR, Audio/Speech, URLs) is converted by a dedicated extractor into a normalized plain text object. That single text object is then fed through the common NLP preprocessing, scoring, and evaluation pipeline.',
  },
];

export default function AcademicGuidePage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [activeCategory, setActiveCategory] = useState('All');
  const [expandedIndex, setExpandedIndex] = useState(null);

  const categories = ['All', 'Core NLP', 'Preprocessing', 'Extractive & TF-IDF', 'Transformers & Deep Learning', 'Chunking & Long Documents', 'Evaluation & Metrics', 'Architecture'];

  const filteredQA = VIVA_QA.filter((item) => {
    const matchesCategory = activeCategory === 'All' || item.category === activeCategory;
    const matchesSearch = item.question.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          item.answer.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Page Title Banner */}
      <div className="glass-card" style={{ padding: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
          <div style={{ padding: 10, background: 'var(--primary-gradient)', borderRadius: 'var(--radius-md)', color: 'white' }}>
            <BookOpen size={24} />
          </div>
          <div>
            <h1 style={{ fontSize: '1.5rem', fontWeight: 800 }}>Academic Viva Guide & NLP Formulas</h1>
            <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>
              Comprehensive 5th-Semester Natural Language Processing reference for project evaluation & viva examination
            </p>
          </div>
        </div>

        {/* Search & Category Filter */}
        <div style={{ marginTop: 20, display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              placeholder="Search viva questions (e.g. TF-IDF, Lemmatization, ROUGE, Transformer, Chunking)..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: 40 }}
            />
          </div>

          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {categories.map((cat) => (
              <button
                key={cat}
                className={`preset-chip ${activeCategory === cat ? 'active' : ''}`}
                onClick={() => setActiveCategory(cat)}
                style={{ fontSize: '0.8rem', padding: '6px 12px' }}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Viva Q&A Accordion List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        {filteredQA.map((qa, idx) => {
          const isExpanded = expandedIndex === idx;
          return (
            <div
              key={idx}
              className="glass-card"
              style={{
                padding: 18,
                cursor: 'pointer',
                borderColor: isExpanded ? 'var(--primary)' : 'var(--border-color)',
                background: isExpanded ? 'rgba(99, 102, 241, 0.05)' : 'var(--bg-card)',
              }}
              onClick={() => setExpandedIndex(isExpanded ? null : idx)}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span className="badge badge-indigo">{qa.category}</span>
                  <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                    Q: {qa.question}
                  </h3>
                </div>
                {isExpanded ? <ChevronUp size={18} style={{ color: 'var(--primary)' }} /> : <ChevronDown size={18} style={{ color: 'var(--text-muted)' }} />}
              </div>

              {isExpanded && (
                <div style={{ marginTop: 14, paddingTop: 14, borderTop: '1px solid var(--border-color)', fontSize: '0.92rem', lineHeight: 1.7, color: 'var(--text-secondary)' }}>
                  <strong style={{ color: 'var(--text-accent)' }}>Answer: </strong>
                  {qa.answer}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Core Mathematical Formulations Showcase */}
      <div className="glass-card" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Code size={20} style={{ color: 'var(--accent-cyan)' }} />
          <h2 style={{ fontSize: '1.2rem', fontWeight: 800 }}>Core Mathematical Formulas Implemented</h2>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 16 }}>
          <div style={{ padding: 16, background: 'var(--bg-input)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-accent)', marginBottom: 6 }}>1. TF-IDF Formula</h4>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', background: 'rgba(0,0,0,0.3)', padding: 10, borderRadius: 'var(--radius-sm)', lineHeight: 1.6 }}>
              TF(t, d) = 1 + ln(count(t, d))<br />
              IDF(t, D) = ln((1 + N) / (1 + df(t))) + 1<br />
              TF-IDF = TF(t, d) * IDF(t, D)
            </div>
          </div>

          <div style={{ padding: 16, background: 'var(--bg-input)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent-emerald)', marginBottom: 6 }}>2. Extractive Sentence Score</h4>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', background: 'rgba(0,0,0,0.3)', padding: 10, borderRadius: 'var(--radius-sm)', lineHeight: 1.6 }}>
              Score(Si) = w_tfidf * TFIDF(Si)<br />
              &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ w_pos * Pos(Si)<br />
              &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ w_kw * KW(Si)<br />
              &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ w_len * Len(Si)<br />
              &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ w_title * TitleSim(Si)
            </div>
          </div>

          <div style={{ padding: 16, background: 'var(--bg-input)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent-purple)', marginBottom: 6 }}>3. ROUGE Evaluation</h4>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', background: 'rgba(0,0,0,0.3)', padding: 10, borderRadius: 'var(--radius-sm)', lineHeight: 1.6 }}>
              ROUGE-1 Recall = Count(Cand ∩ Ref) / |Ref|<br />
              ROUGE-1 Prec = Count(Cand ∩ Ref) / |Cand|<br />
              F1 = 2 * (Prec * Rec) / (Prec + Rec)<br />
              ROUGE-L = LCS(Cand, Ref) / |Ref|
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
