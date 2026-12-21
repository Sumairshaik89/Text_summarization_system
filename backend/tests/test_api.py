"""Automated integration tests for FastAPI REST endpoints."""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "endpoints" in data


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "capabilities" in data


def test_models_endpoint():
    response = client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "methods" in data
    assert len(data["methods"]) >= 3
    assert "length_presets" in data


def test_summarize_text_extractive():
    sample_text = """
    Natural language processing (NLP) is an interdisciplinary subfield of computer science and linguistics.
    It is primarily concerned with giving computers the ability to support and manipulate human language.
    It involves processing natural language datasets, such as text corpora or speech corpora.
    Recent advances in deep learning have transformed NLP systems into powerful generative models.
    Text summarization aims to condense large texts while preserving the most important semantic information.
    """
    payload = {
        "text": sample_text,
        "input_type": "text",
        "method": "extractive",
        "length_preset": "medium",
        "include_nlp_analysis": True,
    }
    response = client.post("/api/summarize/text", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["method"] == "extractive"
    assert len(data["summary_text"]) > 0
    assert data["summary_word_count"] < data["original_word_count"]
    assert "keywords" in data
    assert len(data["keywords"]) > 0
    assert data["nlp_analysis"] is not None
    assert len(data["nlp_analysis"]["sentence_scores"]) > 0


def test_summarize_text_too_short():
    payload = {
        "text": "Too short",
        "method": "extractive",
    }
    response = client.post("/api/summarize/text", json=payload)
    assert response.status_code in (400, 422)


def test_compare_endpoint():
    payload = {
        "candidate_summary": "Natural language processing enables computers to understand human language.",
        "reference_summary": "NLP allows computers to comprehend and process human language.",
    }
    response = client.post("/api/summarize/compare", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["evaluation"]["has_reference"] is True
    assert data["evaluation"]["rouge_1_f1"] is not None


def test_history_endpoints():
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "items" in data


def test_export_txt_endpoint():
    payload = {
        "source_name": "Test Document",
        "input_type": "text",
        "method": "extractive",
        "summary_text": "This is an executive summary of the processed text.",
        "original_words": 100,
        "summary_words": 10,
        "compression_ratio": 0.10,
        "processing_time_ms": 12.5,
    }
    response = client.post("/api/export/txt", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "MULTI-INPUT NLP TEXT SUMMARIZATION SYSTEM" in response.text
