# RAG GraphRAG And Retrieval

## V1 Retrieval

The default retrieval path is:

```text
user question
  -> classify intent and filters
  -> retrieve chunks from selected knowledge base
  -> retrieve related graph concepts from selected knowledge base
  -> rerank evidence
  -> generate answer with citations
```

## GraphRAG Boundary

V1 GraphRAG is lightweight. PostgreSQL stores graph structure first. `GraphStore` hides storage details so Neo4j or FalkorDB can be introduced later.

Graph output is never final evidence by itself. It can expand concepts, related claims, and navigation paths, but the answer must cite transcript chunks.

## Answer Requirements

Every answer must include:

- source chunk IDs
- video or source links
- timestamps where available
- related concepts
- selected `knowledge_base_id`

## Isolation Test

A query in `career` must not retrieve chunks, graph nodes, graph edges, creators, or videos from `ai`, and vice versa.

