"""Minimal tests for SPEC001 components. No real OpenAI API calls."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.api import app
from app.skill_loader import load_skill, SKILL_PATH
from app.rag_service import find_knowledge_files, chunk_document


client = TestClient(app)


# --- Existing health test ---

def test_health_returns_200():
    response = client.get("/")
    assert response.status_code == 200


def test_health_status_ok():
    response = client.get("/")
    data = response.json()
    assert data["status"] == "ok"


def test_health_service_name():
    response = client.get("/")
    data = response.json()
    assert data["service"] == "amazon-ads-analyzer"


# --- Skill loading test ---

def test_skill_md_can_be_loaded():
    assert SKILL_PATH.exists(), f"SKILL.md not found at {SKILL_PATH}"
    content = load_skill()
    assert len(content) > 0
    assert "amazon-ppc-analysis" in content


# --- Knowledge files test ---

def test_knowledge_files_found():
    files = find_knowledge_files()
    assert len(files) > 0, "No knowledge .md files found"
    for f in files:
        assert f.suffix == ".md"


# --- Document chunking test ---

def test_chunk_document_returns_chunks():
    sample_text = "This is a test paragraph about Amazon PPC.\n\nAnother paragraph about ACoS optimization.\n\nA third paragraph about negative keywords."
    chunks = chunk_document(sample_text, "test_file.md")
    assert len(chunks) >= 1
    assert chunks[0]["source_file"] == "test_file.md"
    assert "chunk_id" in chunks[0]
    assert "content" in chunks[0]


# --- Agent endpoint validation test ---

def test_agent_endpoint_rejects_invalid_input():
    response = client.post("/generate-agent-report", json={})
    assert response.status_code == 422


def test_agent_endpoint_rejects_missing_summary():
    response = client.post("/generate-agent-report", json={"foo": "bar"})
    assert response.status_code == 422
