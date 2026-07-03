# Project Charter

## Product

OneKnows is a multi-domain personal knowledge Q&A platform. It turns high-quality creator content into searchable, citable knowledge bases.

The first built-in domains are:

- `career`: workplace, career coaching, communication, management, and personal growth.
- `ai`: AI tools, research, engineering practice, industry movement, and product strategy.

## First Principles

- PC Web v1 must prove the complete loop: ingestion, transcript chunks, retrieval, GraphRAG assistance, streaming answers, and citations.
- Mini program v2 and app v3 must reuse the same API, domain model, and design tokens.
- Knowledge bases are isolated by default. Cross-domain retrieval is out of scope for v1.
- The product must be useful with plain RAG first. GraphRAG is an enhancement layer, not a separate graph platform.
- Answers must be grounded in transcript chunks, video links, timestamps, and related concepts.

## Current Repository Boundary

This repository currently contains an earlier news aggregation app. Creator RAG work should be introduced incrementally, using these documents as the migration contract.

## Non Goals For V1

- No public SaaS.
- No unauthorized bulk scraping as a core feature.
- No full knowledge graph platform.
- No global cross-domain search.
- No mobile-first rebuild before PC Web is complete.
