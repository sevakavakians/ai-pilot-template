# Repository Guidelines

## Project Structure & Module Organization
`planning-docs/` holds workflow state and is read-only for builders—trigger the project-manager agent for edits. Product, design, dev, and ops references live in `docs/`, while interim HR analysis exports sit under `docs/src/`. Tests, fixtures, and result templates stay in `tests/` (unit, integration, e2e, performance, security). Bootstrap utilities such as `setup.sh`, `README.md`, and CLAUDE.md anchor the repo root.

## Build, Test, and Development Commands
Run `make build` to compile/install dependencies, then `./run.sh` for the default entrypoint. `make dev` starts the hot-reload stack; use `docker-compose up` when you need Postgres/Redis locally. Apply schema work with `npm run migrate:up`, seed data through `npm run seed:dev`, and keep quality gates via `make lint` plus `make test` (Jest/Supertest/Cypress). For long or critical suites, trigger the `test-analyst` agent rather than running them manually.

## Coding Style & Naming Conventions
Follow `docs/development/CONVENTIONS.md`: camelCase variables/functions, PascalCase classes, kebab-case files, and mirrored `*.test.ts` or `*.spec.ts` siblings. Prefer TypeScript with strict types, 2-space indentation, and import groups (built-ins → third-party → local). Prettier and ESLint back Husky pre-commit hooks, so run `npm install` and `make lint` before every PR. Keep TODO/FIXME tags owner-stamped (`// TODO(jane): … - 2024-05-10`).

## Testing Guidelines
Author tests beside code in `tests/<layer>/` using the AAA or Given-When-Then patterns from `docs/development/TESTING.md`. Target ≥80% coverage for unit suites and ≥60% for integration; E2E checks focus on critical journeys. Name files after the subject module (`user-service.ts` → `tests/unit/user-service.test.ts`) and store deterministic data in `tests/fixtures/`. Let the test-analyst agent refresh `tests/TEST-RESULTS.md` after significant runs.

## Commit & Pull Request Guidelines
Commits follow Conventional Commit syntax (`type(scope): subject`) with types such as feat, fix, docs, test, and chore. Keep subjects ≤72 chars and describe breaking changes in the body footer. Branches should map to backlog items (`feature/ATS-sync`) and include lint/test verification before push. Pull requests need a short summary, linked issue, screenshots for UX updates, and explicit notes for config or schema changes. Never edit `planning-docs/` directly—after finishing work, ping the project-manager agent so it can log progress and reorder tasks.

## Security & Configuration Tips
Use `.env` (copied from `.env.example`) for secrets, never committing credentials. Rotate keys locally and document new variables in `docs/development/SETUP.md`. Validate and sanitize all inputs per the conventions doc, mask sensitive fields in logs, and describe new integration scopes plus retention expectations inside `docs/technical/INTEGRATIONS.md` so downstream agents inherit the right guardrails.
