from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "source-of-truth"


REQUIRED_DOCS = [
    "00-project-charter.md",
    "01-architecture.md",
    "02-data-sources-and-compliance.md",
    "03-domain-model.md",
    "04-ingestion-pipeline.md",
    "05-rag-graphrag-and-retrieval.md",
    "06-api-contract.md",
    "07-plugin-contract.md",
    "08-frontend-architecture.md",
    "09-design-system.md",
    "10-ux-flows-and-states.md",
    "11-development-and-testing.md",
    "12-open-source-governance.md",
]


def test_source_of_truth_docs_exist():
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert missing == []


def test_core_decisions_are_documented():
    combined = "\n".join((DOCS / name).read_text(encoding="utf-8") for name in REQUIRED_DOCS)

    for required in [
        "knowledge_base_id",
        "career",
        "ai",
        "GraphRAG",
        "transcript chunks",
        "response.output_text.delta",
        "plugin-manifests/validate",
        "Next.js App Router",
        "Taro React",
        "Flutter",
        "design tokens",
    ]:
        assert required in combined


def test_source_of_truth_docs_have_no_mojibake():
    bad_tokens = [
        "\ufeff",
        "\ufffd",
        "\u0432\u0402",
        "\u0436\u2013",
        "\u0437\u201d",
        "\u043f\u0458",
        "\u0440\u045f",
    ]

    for doc in REQUIRED_DOCS:
        text = (DOCS / doc).read_text(encoding="utf-8")
        for token in bad_tokens:
            assert token not in text, f"{doc} contains mojibake token {token}"
