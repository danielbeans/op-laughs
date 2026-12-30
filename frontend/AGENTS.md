# AGENTS.md — frontend (React + TypeScript + TanStack)

Not started: this is the plan. Repo-wide rules live in `../AGENTS.md`. Tools run on the host, like the backend's. When scaffolding, pin Node and pnpm in the root `mise.toml`, add frontend steps to the make targets (`setup`, `dev`, `gen`, `gen-check`, `fmt`, `fmt-check`, `lint`, `types`, `test-fast`), and keep `./check.sh` under 25s.

## Stack

- React + TypeScript (`strict`, `noUncheckedIndexedAccess`), Vite.
- TanStack Router, file-based via `@tanstack/router-plugin/vite`; generates `src/routeTree.gen.ts` (committed, do not edit).
- TanStack Query for all server state.
- API client: `openapi-fetch` typed by `openapi-typescript` output from `../backend/openapi.json` → `src/api/schema.gen.ts` (do not edit; regenerate with `make gen`).
- Tests: Vitest + Testing Library. Lint/format: ESLint (flat config, typescript-eslint) + Prettier.
- pnpm; commit the lockfile.
- Styling: **not chosen yet**. Ask before adding a CSS framework or component library.

## Layout

```
frontend/
├── src/
│   ├── main.tsx            # router + QueryClient providers
│   ├── routeTree.gen.ts    # generated
│   ├── routes/             # file-based routes (TanStack Router conventions)
│   │   ├── __root.tsx
│   │   ├── index.tsx                   # browse / search laughs
│   │   ├── characters/index.tsx
│   │   └── characters/$slug.tsx        # character page with their laughs + clips
│   ├── api/
│   │   ├── schema.gen.ts   # generated
│   │   ├── client.ts       # single openapi-fetch client, baseUrl "/api/v1"
│   │   └── queries/        # queryOptions factories per resource
│   ├── features/           # feature-scoped components/hooks (laughs, characters, upload, player)
│   └── components/         # shared, domain-agnostic UI
└── vite.config.ts
```

## Dev server

`vite.config.ts` must keep:

- `server.port: 5173`, `server.strictPort: true`.
- `server.proxy['/api']` → the API dev server on `localhost`, port from `API_PORT`. Code always calls relative `/api/v1/...`; never hardcode an API origin.

## Data fetching

- Every query is defined once as a `queryOptions(...)` factory in `src/api/queries/`. Components and loaders import the factory; no inline query keys.
- Query keys are hierarchical arrays: `['characters']`, `['characters', slug]`, `['laughs', { characterSlug, q }]`.
- Route loaders prefetch with `queryClient.ensureQueryData(factory(...))`; components read with `useSuspenseQuery(factory(...))`. Router context carries the `QueryClient`.
- Search/filter state lives in the URL via route `validateSearch` (typed), not in component state, so views are linkable.
- Mutations invalidate the narrowest affected key.
- Never `fetch` directly; always the typed client.

## Media

- Audio playback: one shared player (feature `player`) so only one laugh plays at a time; native `<audio>` element. Clip URLs come from the API (presigned or public); never construct storage URLs client-side.
- Upload: request presigned PUT from API → `PUT` the file directly to the returned URL with the exact `Content-Type` that was signed → call the API confirm endpoint. Validate type/size client-side before requesting, but the backend is authoritative.

## Conventions

- Components: PascalCase files. Hooks: `useX.ts`. No default exports except where TanStack Router file routes require `Route` exports.
- No `any`; no non-null `!` on API data. Handle the optional fields the schema declares.
- Accessibility: play buttons have labels naming the character and laugh; keyboard-operable player.

## Testing

- Test user-visible behavior (renders the laugh list for a character, search params filter results, upload shows an error on rejected type). Mock at the network boundary (MSW or a stubbed openapi-fetch client), not TanStack internals.
