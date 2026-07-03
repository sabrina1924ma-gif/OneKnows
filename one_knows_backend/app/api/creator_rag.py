import asyncio
import json
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


router = APIRouter(prefix="/api/v1", tags=["creator-rag"])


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


def _validate_manifest(manifest: PluginManifest) -> list[str]:
    errors: list[str] = []

    if manifest.knowledge_base_id not in KNOWLEDGE_BASES:
        errors.append("knowledge_base_id must be one of: career, ai")

    source = manifest.source
    for field in ["external_id", "title", "url"]:
        if not source.get(field):
            errors.append(f"source.{field} is required")

    creator = manifest.creator
    for field in ["external_id", "display_name", "platform"]:
        if not creator.get(field):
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
        yield _sse("response.created", {"id": response_id, "knowledge_base_id": knowledge_base_id})
        yield _sse("retrieval.started", {"id": response_id, "query": request.question})
        yield _sse("retrieval.delta", {"id": response_id, "message": "mock retrieval: no indexed chunks yet"})
        yield _sse(
            "citation.delta",
            {
                "id": response_id,
                "knowledge_base_id": knowledge_base_id,
                "citations": [],
            },
        )
        yield _sse(
            "response.output_text.delta",
            {
                "id": response_id,
                "text": "No indexed creator transcripts are available yet.",
            },
        )
        await asyncio.sleep(0)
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
