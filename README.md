# OneKnows

OneKnows is being shaped into a multi-domain personal knowledge Q&A platform for creator content. The first product target is a PC web experience for two isolated knowledge bases:

- `career`: workplace and career guidance
- `ai`: AI industry, tools, research, and practice

The current codebase still contains an earlier news aggregation app. New Creator RAG and GraphRAG work should follow the source-of-truth documents in `docs/source-of-truth/` before changing product behavior.

## Source Of Truth

Start here:

- [Project Charter](docs/source-of-truth/00-project-charter.md)
- [Architecture](docs/source-of-truth/01-architecture.md)
- [API Contract](docs/source-of-truth/06-api-contract.md)
- [Frontend Architecture](docs/source-of-truth/08-frontend-architecture.md)
- [Design System](docs/source-of-truth/09-design-system.md)

Rules:

- Every creator, video, chunk, tag, concept, claim, graph node, and graph edge belongs to one `knowledge_base_id`.
- Default retrieval never mixes `career` and `ai`.
- GraphRAG helps navigation and reasoning, but final answers must cite transcript chunks.
- PC Web comes first. Mini program and app clients reuse the same API and product structure later.
- Data source integrations must preserve authorization, copyright, retention, and deletion boundaries.

## Verification

### Backend

Create/sync the Python environment with uv:

```bash
cd one_knows_backend
uv sync --dev
uv run --project .. python seed.py
```

Run the acceptance checks:

```bash
uv run pytest one_knows_backend/tests
```

Run the backend locally:

```bash
uv run uvicorn app.main:app --app-dir one_knows_backend --host 0.0.0.0 --port 8000 --reload
```

backend_base_url：

```bash
http://localhost:8000
http://localhost:8000/docs
http://localhost:8000/api/health
http://localhost:8000/api/v1/knowledge-bases
```

Add dependencies only through uv:

```bash
uv add <package>
uv add --dev <package>
```

### Frontend

```powershell
cd D:\Project\python\OneKnows\one_knows_frontend
npm install
npm run dev
```

frontend_base_url：

```text
http://localhost:5173
```


**Fixed startup process **

```powershell
cd D:\Project\python\OneKnows\one_knows_backend
uv run --project .. uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

```powershell
cd D:\Project\python\OneKnows\one_knows_frontend
npm run dev
```

if Python dependencies change, run

```powershell
uv sync --dev
```

if npm dependencies change, run

```powershell
npm install
```

```powershell
uv run --project .. python seed.py
```
if database change, run
