# Plugin Contract

## Goal

Plugins let users import external creator metadata and transcript manifests without making risky collectors part of the core app.

## Manifest Format

Plugin output should be JSONL or JSON with these fields:

```json
{
  "knowledge_base_id": "ai",
  "creator": {
    "external_id": "creator_external",
    "display_name": "Creator Name",
    "platform": "douyin"
  },
  "source": {
    "external_id": "video_external",
    "title": "Video title",
    "url": "https://example.com/video",
    "published_at": "2026-07-04T00:00:00Z"
  },
  "transcript": [
    {
      "start_ms": 0,
      "end_ms": 12000,
      "text": "Transcript text."
    }
  ]
}
```

## Validation

`POST /plugin-manifests/validate` checks required fields, URL shape, duplicate external IDs, timestamp order, and `knowledge_base_id`.

## Security

Plugin manifests must not contain cookies, auth tokens, or platform session material.

