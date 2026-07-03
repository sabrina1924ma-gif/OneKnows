# Frontend Architecture

## PC Web V1

Target stack:

- Next.js App Router
- TypeScript
- Tailwind
- shadcn/ui
- lucide
- motion

Context7 documentation confirms the current Next.js App Router model uses layouts for shared UI, Client Components for browser hooks such as navigation state, and Route Handlers/ReadableStream patterns for API and streaming integration.

## Routes

Use route organization that makes the selected knowledge base visible:

```text
/(knowledge)/career
/(knowledge)/career/chat
/(knowledge)/career/sources
/(knowledge)/career/ingest
/(knowledge)/ai
/(knowledge)/ai/chat
/(knowledge)/ai/sources
/(knowledge)/ai/ingest
```

## State

- Server state: TanStack Query or a thin equivalent.
- Local UI state: React state or Zustand.
- SSE chat stream: a dedicated client SDK.
- Knowledge base selection: explicit route state, not hidden global state.

## Mini Program V2

Taro React is the target. Context7 documentation confirms Taro supports React-style development and compilation to multiple mini program platforms. Mini program scope is limited to high-frequency Q&A, history, evidence viewing, and light settings.

## App V3

Flutter is the target. Context7 documentation confirms responsive/adaptive layout patterns through `LayoutBuilder`, orientation-aware layout, and theming primitives. App scope adds high-quality mobile experience, offline cache, and system share entry.

