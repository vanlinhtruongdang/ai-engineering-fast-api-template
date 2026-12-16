# Contributor guide

This directory is the repository's coding and writing harness. It gives an agent enough context to change the FastAPI foundation without guessing which layer owns a contract or which verification is meaningful. [AGENTS.md](../AGENTS.md) is the mandatory entry point and routing table; the guides below are the detailed source of truth for their subjects.

## What this template currently contains

- `app/main.py` exposes the application and local server entry point; `app/api/app.py` creates the app, installs request ID and CORS middleware, owns lifespan, and mounts the API router.
- `app/api/v1/` defines versioned HTTP routes. `app/schemas/` defines response contracts. `app/services/` owns health and application metadata. `app/core/` owns settings, logging, and request context.
- `app/mcp/` explicitly exposes shared services through the official MCP SDK v2. HTTP is opt-in at `/mcp/` with bearer and Host/Origin protection; `python -m app.mcp` runs stdio independently of FastAPI. Start with the [MCP quickstart](../docs/mcp/quickstart.md).
- Root `/health` and `/ready` are probe endpoints; `/api/v1/health`, `/api/v1/health/ready`, and `/api/v1/` are versioned routes. The baseline readiness response is `ok` because no mandatory external dependency is configured.
- `app/agents/`, `app/pipelines/`, `app/db/`, `app/models/`, `app/repositories/`, `app/common/`, and `app/utils/` are empty extension packages. Their names do not promise a database, agent runtime, model provider, or workflow engine.
- `pyproject.toml`, `scripts/verify.sh`, `scripts/test-suite.sh`, and `.github/workflows/ci.yml` define the actual quality gates. `uv.lock` pins the current Python dependency resolution.

Read [the architecture guide](../docs/architecture.md) for the application boundary. Confirm behavior in source and tests before describing it as a guarantee.

## Guide map

| Guide | Owns |
| --- | --- |
| [Evidence and scope](evidence-and-scope.md) | Source priority, fact versus assumption, change boundary, handoff evidence |
| [Python and FastAPI](python-fastapi-conventions.md) | Module ownership, request flow, contracts, settings, async and logging rules |
| [Testing](testing-guidelines.md) | Test taxonomy, fixtures, deterministic checks, coverage reports |
| [Performance](performance-guidelines.md) | Measurements and performance-sensitive changes |
| [Agent design](agent-design-principles.md) | AI agent, prompt, tool, and workflow contracts when a project adds them |
| [MCP](mcp-guidelines.md) | Explicit capability registration, shared service/schema ownership, transports, authentication and client checks |
| [GitNexus](gitnexus-guidelines.md) | Index lifecycle, impact queries, staged change review |
| [Git conventions](git-conventions.md) | Branches, staging, commits, preserving work |
| [Working checklist](workflow-checklist.md) | Task sequence and verification handoff |
| [Agent orchestration](agent-orchestration.md) | Triage levels, confirmed teams, model and effort for Claude Code, Codex, Antigravity and GitHub Copilot, pull request review loop |
| [Evidence-led writing](ai-writing-harness.md) | Claims, structure, citations, and review of authored text |
| [Demo clips](demo-clips.md) | Recording pull request demo clips: recorder, narration kit, title card, captions, boxes, pacing, checks |
| [Diagrams](diagram-guidelines.md) | Visual design, orthogonal routing, Draw.io source, reading guide, screenshots, references |

Native role definitions for `scout`, `builder` and `reviewer` live in `.claude/agents/` (Claude Code), `.codex/agents/` (Codex), `.agents/agents/` (Antigravity) and `.github/agents/` (GitHub Copilot). Copilot profiles inherit repository instructions through `include-custom-instructions: true`; Copilot also uses `AGENTS.md`, `.github/copilot-instructions.md` and the shared skills in `.agents/skills/`.

## How to use the rules

1. Identify the reader or caller, the behavior or artifact being changed, and its source of truth. A user request and current public contract take priority over assumptions and old prose.
2. Read only the guides matched by `AGENTS.md`, then inspect the concrete implementation. When two guides cover the same action, use the subject guide for detail and the working checklist for sequence.
3. Keep one owner for each rule. Update a guide when its rule changes; keep `AGENTS.md` and this index focused on routing. Do not copy an entire guide into agent-specific entry files.
4. Treat template guidance as a baseline for a new project. When a real service adds a database, model provider, agent, or frontend, update its contracts, guides, and checks to describe the actual system. When the project adopts normative design documents, keep the design and implementation boundary explicit ([evidence and scope](evidence-and-scope.md#current-behavior-and-target-design)).

Do not treat a green lint run, an empty graph result, or polished prose as proof of runtime behavior. Report the evidence and its boundary.
