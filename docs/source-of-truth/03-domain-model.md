# Domain Model

## Core Entities

- `knowledge_base`: built-in IDs are `career` and `ai`.
- `creator`: a person, account, podcast, channel, or source collection.
- `source`: original import source, authorization source, or plugin manifest source.
- `video`: source item with title, URL, creator, publish time, and platform metadata.
- `transcript`: normalized transcript for one source item.
- `chunk`: retrieval unit with text, time range, token count, and embedding metadata.
- `tag`: controlled or model-suggested labels.
- `concept`: extracted idea, method, skill, tool, or theme.
- `claim`: a creator statement or distilled viewpoint grounded in chunks.
- `graph_node`: concept, creator, video, claim, or topic node.
- `graph_edge`: typed relation between graph nodes.

## Required Field

Every entity above, except global configuration tables, must carry `knowledge_base_id`.

## Minimal Chunk Payload

```json
{
  "knowledge_base_id": "career",
  "creator_id": "creator_123",
  "video_id": "video_456",
  "chunk_id": "chunk_789",
  "source_url": "https://example.com/video",
  "title": "How to manage upward",
  "start_ms": 125000,
  "end_ms": 158000,
  "concepts": ["expectation management"]
}
```

