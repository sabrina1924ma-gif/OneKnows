# Architecture

## Target Shape

The target system is:

```text
PC Web
  -> FastAPI API
  -> Worker
  -> PostgreSQL metadata and graph tables
  -> Qdrant vector indexes
  -> GraphStore interface
  -> model providers for ASR, embeddings, reranking, generation
```

## Services

- `api`: FastAPI REST and SSE endpoints.
- `worker`: long-running ingestion, transcript cleanup, chunking, embedding, graph extraction, and indexing.
- `postgres`: metadata, jobs, domain graph, citations, and audit records.
- `qdrant`: vector indexes, one collection or partition strategy per knowledge base.
- `graph_store`: first implemented on PostgreSQL tables, later swappable to Neo4j or FalkorDB through an interface.

## Knowledge Base Isolation

`knowledge_base` is a first-class entity. Every creator, video, transcript, chunk, tag, concept, claim, graph node, and graph edge must include `knowledge_base_id`.

All retrieval steps must filter by the selected knowledge base:

```text
selected knowledge base
  -> query planning
  -> vector retrieval
  -> graph retrieval
  -> evidence reranking
  -> answer generation
```

## Current Repo Migration

Do not rewrite the existing news aggregation app in one step. Introduce Creator RAG behind new modules and contracts, then migrate UI and storage deliberately.
