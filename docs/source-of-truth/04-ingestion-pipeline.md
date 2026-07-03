# Ingestion Pipeline

## Stages

```text
discover source items
  -> validate authorization and manifest
  -> fetch metadata
  -> fetch or receive transcript/media
  -> transcribe if needed
  -> clean transcript
  -> split chunks
  -> extract tags, concepts, and claims
  -> embed chunks
  -> upsert vectors
  -> upsert graph nodes and edges
  -> mark job completed
```

## Jobs

Ingestion must run in a worker, not directly inside request handling. Jobs expose:

- `queued`
- `running`
- `completed`
- `failed`
- `cancelled`

## Idempotency

Each source item must have a stable external key. Re-ingestion should update changed metadata and chunks instead of duplicating them.

## Retention

Temporary media files are deleted after transcript extraction or after a failure TTL. Transcript and metadata retention follows user settings and source permissions.

