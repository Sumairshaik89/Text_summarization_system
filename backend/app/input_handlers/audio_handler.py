"""Audio and voice speech-to-text transcriber module."""

import os
import io
import wave
from typing import Dict, Any, Union, Optional
from pathlib import Path

from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text
from backend.app.core.logging import logger


class AudioHandler(BaseInputHandler):
    """
    Transcribes spoken audio files (WAV, MP3, M4A, WEBM) into text using Whisper
    or SpeechRecognition.
    """

    def __init__(self):
        self._whisper_model = None

    def _get_audio_duration_wav(self, file_path_or_bytes: Union[str, Path, bytes]) -> Optional[float]:
        """Calculates audio duration for WAV files."""
        try:
            if isinstance(file_path_or_bytes, (str, Path)):
                with wave.open(str(file_path_or_bytes), "r") as wav_file:
                    frames = wav_file.getnframes()
                    rate = wav_file.getframerate()
                    return round(frames / float(rate), 2)
            else:
                with wave.open(io.BytesIO(file_path_or_bytes), "r") as wav_file:
                    frames = wav_file.getnframes()
                    rate = wav_file.getframerate()
                    return round(frames / float(rate), 2)
        except Exception:
            return None

    def extract_text(
        self,
        source: Union[str, Path, bytes],
        filename: Optional[str] = None,
        language: Optional[str] = "en",
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Transcribes audio file to normalized text.
        """
        temp_path = None
        duration = None

        try:
            # If bytes, write to temporary file for audio decoding
            if isinstance(source, bytes):
                ext = Path(filename).suffix if filename else ".wav"
                if not ext:
                    ext = ".wav"
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
                    tmp.write(source)
                    temp_path = tmp.name
                audio_file_path = temp_path
            else:
                audio_file_path = str(source)

            # Try to get duration
            duration = self._get_audio_duration_wav(audio_file_path)

            transcription_text = ""

            # Strategy 1: Whisper / faster-whisper if available
            try:
                import whisper
                if self._whisper_model is None:
                    logger.info("Loading Whisper 'base' / 'tiny' model...")
                    self._whisper_model = whisper.load_model("base")
                
                result = self._whisper_model.transcribe(audio_file_path, language=language)
                transcription_text = result.get("text", "").strip()
                logger.info(f"Whisper transcription completed: {len(transcription_text.split())} words.")
            except ImportError:
                # Strategy 2: SpeechRecognition library
                logger.info("Whisper not installed. Falling back to SpeechRecognition...")
                import speech_recognition as sr
                recognizer = sr.Recognizer()

                # If file is not WAV, speech_recognition requires WAV format
                if not audio_file_path.lower().endswith(".wav"):
                    # Attempt pydub conversion to wav if available
                    try:
                        from pydub import AudioSegment
                        sound = AudioSegment.from_file(audio_file_path)
                        wav_tmp = audio_file_path + ".converted.wav"
                        sound.export(wav_tmp, format="wav")
                        audio_file_path = wav_tmp
                    except Exception as conv_err:
                        logger.warning(f"Audio conversion to WAV failed: {conv_err}")

                with sr.AudioFile(audio_file_path) as audio_source:
                    audio_data = recognizer.record(audio_source)
                    transcription_text = recognizer.recognize_google(audio_data)

        except Exception as e:
            err_msg = str(e)
            logger.error(f"Audio transcription error: {err_msg}")
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {"duration_seconds": duration},
                "success": False,
                "error_message": (
                    f"Audio transcription failed: {err_msg}. "
                    "Ensure the audio file is clear and speech is audible."
                ),
            }
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass

        cleaned = clean_text(transcription_text)
        words = cleaned.split()
        sentences = segment_sentences(cleaned)

        if not cleaned:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {"duration_seconds": duration},
                "success": False,
                "error_message": "No recognizable speech was detected in the audio file.",
            }

        return {
            "text": cleaned,
            "word_count": len(words),
            "sentence_count": len(sentences),
            "metadata": {
                "duration_seconds": duration,
                "char_count": len(cleaned),
                "transcription_engine": "Whisper/STT",
            },
            "success": True,
            "error_message": None,
        }
