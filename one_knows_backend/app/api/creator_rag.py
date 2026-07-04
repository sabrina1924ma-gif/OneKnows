import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, AsyncIterator
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..config import settings

router = APIRouter(prefix="/api/v1", tags=["creator-rag"])

PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "chat_system.md"

KNOWLEDGE_BASES = {
    "career": {
        "id": "career",
        "name": "Career Knowledge Base",
        "description": "Workplace, career coaching, communication, and personal growth.",
    },
    "ai": {
        "id": "ai",
        "name": "AI Knowledge Base",
        "description": "AI tools, research, engineering practice, and product strategy.",
    },
}

INGEST_JOBS: dict[str, dict[str, Any]] = {}


class ProviderNotConfigured(RuntimeError):
    pass


class ChatRequest(BaseModel):
    question: str = Field(min_length=1)


class ManifestTranscriptItem(BaseModel):
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    text: str = Field(min_length=1)


class PluginManifest(BaseModel):
    knowledge_base_id: str
    creator: dict[str, Any]
    source: dict[str, Any]
    transcript: list[ManifestTranscriptItem] = Field(min_length=1)


class IngestJobRequest(BaseModel):
    source_type: str = Field(default="manual_import")
    manifest: PluginManifest | None = None


def _require_knowledge_base(knowledge_base_id: str) -> None:
    if knowledge_base_id not in KNOWLEDGE_BASES:
        raise HTTPException(status_code=404, detail="Knowledge base not found")


def _sse(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def _detect_intent(question: str) -> str:
    lowered = question.lower()
    ingest_markers = ["ingest", "import", "upload", "transcript", "source", "crawl", "index"]
    if any(marker in lowered for marker in ingest_markers):
        return "ingest_help"
    return "chat"


async def _stream_provider_answer(*, question: str, knowledge_base_id: str) -> AsyncIterator[str]:
    if not settings.DEEPSEEK_API_KEY:
        raise ProviderNotConfigured("DEEPSEEK_API_KEY is not configured")

    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_BASE_URL,
    )
    stream = await client.chat.completions.create(
        model=settings.DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": _load_system_prompt()},
            {
                "role": "user",
                "content": (
                    f"Knowledge base: {knowledge_base_id}\n"
                    "Current local indexed evidence: none\n\n"
                    f"Question: {question}"
                ),
            },
        ],
        temperature=0.2,
        stream=True,
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


def _validate_manifest(manifest: PluginManifest) -> list[str]:
    errors: list[str] = []
    if manifest.knowledge_base_id not in KNOWLEDGE_BASES:
        errors.append("knowledge_base_id must be one of: career, ai")

    for field in ["external_id", "title", "url"]:
        if not manifest.source.get(field):
            errors.append(f"source.{field} is required")
    for field in ["external_id", "display_name", "platform"]:
        if not manifest.creator.get(field):
            errors.append(f"creator.{field} is required")

    previous_end = -1
    for index, item in enumerate(manifest.transcript):
        if item.end_ms <= item.start_ms:
            errors.append(f"transcript[{index}].end_ms must be greater than start_ms")
        if item.start_ms < previous_end:
            errors.append(f"transcript[{index}] overlaps or is out of order")
        previous_end = item.end_ms
    return errors


@router.get("/knowledge-bases")
async def list_knowledge_bases():
    return list(KNOWLEDGE_BASES.values())


@router.post("/knowledge-bases/{knowledge_base_id}/chat")
async def chat(knowledge_base_id: str, request: ChatRequest):
    _require_knowledge_base(knowledge_base_id)

    async def events():
        response_id = f"resp_{uuid4().hex}"
        intent = _detect_intent(request.question)
        yield _sse(
            "response.created",
            {
                "id": response_id,
                "knowledge_base_id": knowledge_base_id,
                "mode": "no_knowledge_base",
                "intent": intent,
            },
        )
        yield _sse(
            "retrieval.started",
            {
                "id": response_id,
                "query": request.question,
                "mode": "no_knowledge_base",
            },
        )
        yield _sse(
            "retrieval.delta",
            {
                "id": response_id,
                "message": "No local knowledge base chunks are indexed yet.",
            },
        )
        yield _sse(
            "citation.delta",
            {
                "id": response_id,
                "knowledge_base_id": knowledge_base_id,
                "citations": [],
            },
        )

        try:
            async for text in _stream_provider_answer(
                question=request.question,
                knowledge_base_id=knowledge_base_id,
            ):
                yield _sse("response.output_text.delta", {"id": response_id, "text": text})
        except ProviderNotConfigured as exc:
            yield _sse(
                "response.failed",
                {
                    "id": response_id,
                    "error": {
                        "type": "provider_not_configured",
                        "message": str(exc),
                    },
                },
            )
            return
        except Exception as exc:
            yield _sse(
                "response.failed",
                {
                    "id": response_id,
                    "error": {
                        "type": "provider_error",
                        "message": str(exc),
                    },
                },
            )
            return

        yield _sse("response.completed", {"id": response_id})

    return StreamingResponse(events(), media_type="text/event-stream")


@router.get("/knowledge-bases/{knowledge_base_id}/creators")
async def list_creators(knowledge_base_id: str):
    _require_knowledge_base(knowledge_base_id)
    return []


@router.get("/knowledge-bases/{knowledge_base_id}/sources")
async def list_kb_sources(knowledge_base_id: str):
    _require_knowledge_base(knowledge_base_id)
    return []


@router.post("/knowledge-bases/{knowledge_base_id}/ingest/jobs")
async def create_ingest_job(knowledge_base_id: str, request: IngestJobRequest):
    _require_knowledge_base(knowledge_base_id)

    if request.manifest:
        errors = _validate_manifest(request.manifest)
        if errors:
            return {"valid": False, "errors": errors}

    job_id = f"job_{uuid4().hex}"
    INGEST_JOBS[job_id] = {
        "id": job_id,
        "knowledge_base_id": knowledge_base_id,
        "source_type": request.source_type,
        "status": "queued",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return INGEST_JOBS[job_id]


@router.get("/ingest/jobs/{job_id}")
async def get_ingest_job(job_id: str):
    job = INGEST_JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Ingest job not found")
    return job


@router.post("/plugin-manifests/validate")
async def validate_plugin_manifest(manifest: PluginManifest):
    errors = _validate_manifest(manifest)
    return {"valid": not errors, "errors": errors}
