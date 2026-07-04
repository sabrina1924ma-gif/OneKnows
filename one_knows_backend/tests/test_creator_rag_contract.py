from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import creator_rag
from app.api.creator_rag import router


def client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_lists_builtin_knowledge_bases():
    response = client().get("/api/v1/knowledge-bases")

    assert response.status_code == 200
    ids = {item["id"] for item in response.json()}
    assert ids == {"career", "ai"}


def test_plugin_manifest_validation_requires_known_knowledge_base():
    response = client().post(
        "/api/v1/plugin-manifests/validate",
        json={
            "knowledge_base_id": "unknown",
            "creator": {
                "external_id": "creator_1",
                "display_name": "Creator",
                "platform": "douyin",
            },
            "source": {
                "external_id": "video_1",
                "title": "Video",
                "url": "https://example.com/video",
            },
            "transcript": [{"start_ms": 0, "end_ms": 1000, "text": "hello"}],
        },
    )

    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "knowledge_base_id" in response.json()["errors"][0]


def test_chat_stream_uses_contract_events(monkeypatch):
    async def fake_stream(*, question: str, knowledge_base_id: str):
        yield "ok"

    monkeypatch.setattr(creator_rag, "_stream_provider_answer", fake_stream)

    response = client().post(
        "/api/v1/knowledge-bases/career/chat",
        json={"question": "How should I manage upward?"},
    )

    assert response.status_code == 200
    body = response.text
    for event in [
        "response.created",
        "retrieval.started",
        "retrieval.delta",
        "citation.delta",
        "response.output_text.delta",
        "response.completed",
    ]:
        assert f"event: {event}" in body


def test_chat_stream_uses_fake_provider_in_no_kb_mode(monkeypatch):
    async def fake_stream(*, question: str, knowledge_base_id: str):
        assert question == "How should I manage upward?"
        assert knowledge_base_id == "career"
        yield "Use clear expectations"
        yield " and keep a decision log."

    monkeypatch.setattr(creator_rag, "_stream_provider_answer", fake_stream, raising=False)

    response = client().post(
        "/api/v1/knowledge-bases/career/chat",
        json={"question": "How should I manage upward?"},
    )

    assert response.status_code == 200
    body = response.text
    assert '"mode": "no_knowledge_base"' in body
    assert '"citations": []' in body
    assert "Use clear expectations" in body
    assert "and keep a decision log." in body
    assert "response.completed" in body


def test_chat_stream_returns_failed_event_without_provider_key(monkeypatch):
    async def missing_key_stream(*, question: str, knowledge_base_id: str):
        raise creator_rag.ProviderNotConfigured("DEEPSEEK_API_KEY is not configured")
        yield ""

    monkeypatch.setattr(creator_rag, "_stream_provider_answer", missing_key_stream, raising=False)

    response = client().post(
        "/api/v1/knowledge-bases/ai/chat",
        json={"question": "What is RAG?"},
    )

    assert response.status_code == 200
    body = response.text
    assert "response.failed" in body
    assert "DEEPSEEK_API_KEY is not configured" in body
    assert "response.completed" not in body


def test_intent_detection_defaults_to_chat():
    assert creator_rag._detect_intent("How should I handle this workplace issue?") == "chat"
    assert creator_rag._detect_intent("Please ingest a new transcript") == "ingest_help"
