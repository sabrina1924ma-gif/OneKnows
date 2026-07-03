# Open Source Governance

## License Direction

Prefer MIT or Apache-2.0 for the core repository. GPL or unclear-license collectors should remain external plugins or references.

## Contribution Rules

- Contributions must preserve knowledge base isolation.
- Contributions must not introduce unauthorized scraping into core.
- New API behavior must update `06-api-contract.md`.
- New UI primitives must update `09-design-system.md`.
- New source adapters must update `02-data-sources-and-compliance.md` and `07-plugin-contract.md`.

## README Rule

README is an entry summary only. Architecture, UI, API, compliance, and governance decisions live in source-of-truth docs and are linked from README.

