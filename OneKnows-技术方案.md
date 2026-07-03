# OneKnows 技术方案

> 这是旧 AI 资讯聚合项目迁移到 OneKnows 之前的简版说明。新的 Creator RAG / GraphRAG 决策以 `docs/source-of-truth/` 为准。

## 当前状态

- 后端：FastAPI、SQLAlchemy、SQLAdmin、APScheduler。
- 前端：Vue + Vite。
- 本地环境：使用 `uv` 管理 Python 依赖。
- 数据库：本地优先 SQLite，生产可接 PostgreSQL。

## 迁移方向

OneKnows 的目标不是继续扩大资讯聚合，而是逐步迁移为多领域个人知识问答平台：

- `career`：职场知识库。
- `ai`：AI 知识库。
- 默认不跨库检索。
- 回答必须引用 transcript chunk、来源链接和时间戳。

## 开发入口

```bash
uv sync --dev
uv run pytest one_knows_backend/tests
```

## 规则

- 中文内容必须使用 UTF-8 编码。
- `.env`、数据库文件、虚拟环境和 `node_modules` 不提交。
- README 只放入口摘要，架构、接口、合规和设计系统以真源文档为准。
