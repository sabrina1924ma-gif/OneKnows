# Data Sources And Compliance

## Source Types

- `manual_import`: user-provided transcript, link, or file for local testing.
- `authorized_openapi`: official creator or platform authorization path.
- `plugin_manifest`: third-party importer output, validated by manifest, not bundled as core scraping code.

## Boundaries

- Prefer creator authorization and official APIs.
- Store transcript text, metadata, chunk IDs, timestamps, source URLs, and embeddings.
- Do not store original video or audio long term unless the user owns or has permission for the content.
- Secrets, cookies, and tokens must never be logged.
- Deletion and retraction must remove derived chunks, embeddings, and graph records for the affected source.

## Open Source Position

The core repository should be a clean personal knowledge base template. Risky platform collection mechanisms belong outside core as optional user-enabled adapters.

## Douyin/TikTok Note

Official data access generally depends on account authorization and scoped permissions. The architecture must not assume arbitrary public creator feeds are available through official APIs.

