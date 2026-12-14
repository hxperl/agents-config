# agents-config

Version-controlled, reusable configuration for local coding agents.

## Contents

- `machine/codex/AGENTS.md`: machine-wide Codex operating rules
- `machine/claude/CLAUDE.md`: machine-wide Claude operating rules
- `skills/parallel-worker-orchestration`: supervised mixed-provider orchestration
- `skills/hydrogen-worker-orchestration`: quota-aware orchestration for Gemini 4 Hydrogen Low coordinators
- `skills/review-pr-with-intent`: intent-aware pull-request review
- `skills/change-risk-map`: one-file HTML map of a change's risky behavior changes, with truth tables, hover diffs and test evidence
- `skills/erd-screen-map`: local HTML map from app screens to APIs to database tables (PostgreSQL ERD)

## Local targets

| Repository path | Local target |
|---|---|
| `machine/codex/AGENTS.md` | `~/.codex/AGENTS.md` |
| `machine/claude/CLAUDE.md` | `~/.claude/CLAUDE.md` |
| `skills/parallel-worker-orchestration` | `~/.agents/skills/parallel-worker-orchestration` |
| `skills/hydrogen-worker-orchestration` | `~/.agents/skills/hydrogen-worker-orchestration` |
| `skills/review-pr-with-intent` | `~/.codex/skills/review-pr-with-intent` |
| `skills/erd-screen-map` | `~/.agents/skills/erd-screen-map` |
| `skills/change-risk-map` | `~/.agents/skills/change-risk-map` (symlinked from `~/.claude/skills`, `~/.codex/skills`, `~/.qwen/skills`) |

Copy or symlink these paths deliberately. This repository does not include an
automatic installer because replacing machine-wide rules should remain an
explicit operation.

## Excluded state

Credentials, API keys, MCP authentication, provider settings, session history,
logs, caches, per-project approvals, and generated artifacts are intentionally
excluded. Keep provider secrets in their native credential stores.
