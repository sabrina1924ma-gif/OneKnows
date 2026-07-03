# Development And Testing

## Work Order

1. Keep source-of-truth docs current.
2. Add domain and API contracts.
3. Add backend fixtures and fake providers.
4. Add PC Web shell.
5. Wire ingestion and chat with fake data.
6. Add real provider adapters behind interfaces.

## Tests

- Documentation acceptance: required docs exist and contain key decisions.
- API contract: SSE normal output, citations, retrieval progress, failure, cancellation, retry.
- Backend isolation: `career` and `ai` cannot cross-retrieve.
- GraphRAG grounding: graph-assisted answers cite transcript chunks.
- Ingestion retention: temporary media cleanup runs after success or failure TTL.
- Frontend: components use design tokens and shared components.

## CI Rule

Do not call real platform APIs or real model APIs in CI. Use fixtures, fake ASR, fake embedding, fake reranker, and fake generator.

## Encoding Rule

All Chinese text in repository documents, UI copy, scripts, examples, and code comments must be stored as UTF-8. Configuration files such as `pyproject.toml` should be UTF-8 without BOM.

Do not commit mojibake. If Chinese text renders incorrectly, rewrite it as clean UTF-8 Chinese or replace it with clear English before committing.
