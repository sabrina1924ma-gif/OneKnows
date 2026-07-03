from fastapi import FastAPI
from fastapi.testclient import TestClient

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


def test_chat_stream_uses_contract_events():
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
