from collections import Counter


CATEGORIES = [
    {
        "slug": "foundation-models",
        "name": "Foundation Models",
        "description": "Model releases, capabilities, benchmarks, and training.",
        "keywords": ["llm", "model", "gpt", "claude", "gemini", "mistral", "benchmark"],
    },
    {
        "slug": "agents",
        "name": "Agents",
        "description": "Agent systems, workflows, tools, and automation.",
        "keywords": ["agent", "workflow", "tool", "automation"],
    },
    {
        "slug": "rag",
        "name": "RAG",
        "description": "Retrieval, embeddings, vector search, and GraphRAG.",
        "keywords": ["rag", "retrieval", "embedding", "vector", "graphrag"],
    },
    {
        "slug": "ai-products",
        "name": "AI Products",
        "description": "AI product strategy, UX, and launches.",
        "keywords": ["product", "launch", "ux", "pricing"],
    },
    {
        "slug": "ai-safety",
        "name": "AI Safety",
        "description": "Security, alignment, governance, and risk.",
        "keywords": ["safety", "security", "alignment", "governance", "risk"],
    },
    {
        "slug": "other",
        "name": "Other",
        "description": "AI-related content that does not fit another category.",
        "keywords": [],
    },
]


def classify_by_keywords(keywords: list[str] | None) -> list[str]:
    if not keywords:
        return ["other"]

    lowered = [keyword.lower() for keyword in keywords]
    scores: Counter[str] = Counter()
    for category in CATEGORIES:
        for marker in category["keywords"]:
            if any(marker in keyword for keyword in lowered):
                scores[category["slug"]] += 1

    if not scores:
        return ["other"]
    return [slug for slug, _ in scores.most_common(2)]


async def monitor_other_keywords(*_args, **_kwargs) -> dict[str, int]:
    return {}
