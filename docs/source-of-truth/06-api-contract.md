# API Contract

## Base Rules

- API state is explicit. The frontend must not infer retrieval, citation, error, cancel, or retry state from text.
- Every domain endpoint is scoped by `knowledge_base_id`.
- Errors are structured and tagged by layer: product, frontend, interface, backend, database, provider.

## Core Endpoints

- `GET /knowledge-bases`
- `POST /knowledge-bases/{id}/chat`
- `GET /knowledge-bases/{id}/creators`
- `GET /knowledge-bases/{id}/sources`
- `POST /knowledge-bases/{id}/ingest/jobs`
- `GET /ingest/jobs/{job_id}`
- `POST /plugin-manifests/validate`

## SSE Events

The chat stream uses an OpenAI Responses-style event envelope:

- `response.created`
- `retrieval.started`
- `retrieval.delta`
- `citation.delta`
- `response.output_text.delta`
- `response.completed`
- `response.failed`

## Example Event

```json
{
  "event": "citation.delta",
  "data": {
    "knowledge_base_id": "career",
    "chunk_id": "chunk_789",
    "source_url": "https://example.com/video",
    "start_ms": 125000,
    "end_ms": 158000,
    "concepts": ["expectation management"]
  }
}
```

