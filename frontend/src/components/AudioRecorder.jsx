import React, { useState, useRef, useEffect } from 'react';
import { Mic, Square, Loader2, Volume2, AlertCircle } from 'lucide-react';
import { transcribeAudio } from '../services/api';

export default function AudioRecorder({ onTranscriptReady, onError }) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [isProcessing, setIsProcessing] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (audioUrl) URL.revokeObjectURL(audioUrl);
    };
  }, [audioUrl]);

  const startRecording = async () => {
    try {
      audioChunksRef.current = [];
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        const url = URL.createObjectURL(audioBlob);
        setAudioUrl(url);

        // Stop all audio tracks
        stream.getTracks().forEach((track) => track.stop());

        // Send to backend for transcription
        setIsProcessing(true);
        try {
          const res = await transcribeAudio(audioBlob, 'voice_recording.webm');
          if (res.success && res.transcript) {
            onTranscriptReady(res.transcript, {
              duration_seconds: res.duration_seconds || recordingTime,
              source_name: 'Microphone Voice Recording'
            });
          } else {
            onError(res.message || 'No clear speech detected in recording.');
          }
        } catch (err) {
          onError(err.message || 'Speech-to-text processing failed.');
        } finally {
          setIsProcessing(false);
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
      setRecordingTime(0);

      timerRef.current = setInterval(() => {
        setRecordingTime((prev) => prev + 1);
      }, 1000);

    } catch (err) {
      onError('Microphone access was denied or not supported by browser: ' + err.message);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="audio-recorder-container">
      {!isRecording && !isProcessing && (
        <div style={{ textAlign: 'center' }}>
          <button
            className="record-btn-pulsing"
            onClick={startRecording}
            title="Start Microphone Recording"
          >
            <Mic size={28} />
          </button>
          <div style={{ marginTop: 12, fontWeight: 600, fontSize: '0.95rem' }}>
            Click to Start Voice Recording
          </div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 4 }}>
            Speak clearly into your microphone to generate an automated transcript
          </div>
        </div>
      )}

      {isRecording && (
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="status-dot" style={{ background: '#f43f5e', boxShadow: '0 0 10px #f43f5e' }}></span>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '1.25rem', fontWeight: 700, color: '#f43f5e' }}>
              {formatTime(recordingTime)}
            </span>
          </div>

          <button
            className="btn btn-secondary"
            onClick={stopRecording}
            style={{ borderColor: '#f43f5e', color: '#f43f5e' }}
          >
            <Square size={16} fill="#f43f5e" />
            Stop & Transcribe Voice
          </button>
        </div>
      )}

      {isProcessing && (
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
          <Loader2 size={32} className="spin" style={{ color: 'var(--primary)' }} />
          <div style={{ fontWeight: 600 }}>Transcribing speech using Whisper / STT...</div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Converting audio signals to normalized text</div>
        </div>
      )}

      {audioUrl && !isRecording && !isProcessing && (
        <div style={{ marginTop: 12, width: '100%', maxWidth: 400 }}>
          <audio controls src={audioUrl} style={{ width: '100%', height: 38 }} />
        </div>
      )}
    </div>
  );
}
