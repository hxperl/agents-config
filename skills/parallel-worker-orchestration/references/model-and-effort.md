# Choosing the model and the reasoning effort for a worker

Loaded when a wave launches a fresh worker. SKILL.md routes by **family**
(Claude, Gemini on Antigravity, Codex); this file is the tier below it — which
model inside the family, and how hard it should think.

Everything here is either measured on this machine or cited. Re-verify §1
before a wave: accounts, subscriptions and defaults change, and a routing table
that has drifted is worse than none.

---

## Security override (user, 2026-11-14)

OpenCode, OpenCode Go/Zen, `opencode` and `opencode2` are prohibited in all
projects, including discovery, login, smoke tests and routing approved models
through that harness. No project allow-list or provider quota grants an
exception. Do not substitute it when an approved provider is unavailable.
The dated personal Biingle exceptions in SKILL.md are explicit user decisions,
not a general personal-project allowance; read that scope before using them.

## 1. Which agents actually exist here

Families decided by the user on 2026-10-19:

| Agent id | Role | State on this machine |
|---|---|---|
| `claude` | judgment (default pair) | 1 account, active; `worker-start` works (Orca `1.4.216`+) |
| `antigravity` | facts via Hydrogen Low; bounded language work via AGY Sonnet; high-stakes third voice via Carbon High | `agy models` checked 2026-12-17: Hydrogen Low/Medium/High/XHigh, Carbon Low/Medium/High, Neon Low/Medium/High/XHigh, Claude Sonnet/Opus Low/Medium/High. Availability is not a successful dispatch or quota check. |
| `codex` | judgment (default pair), default implementer | Active again since 2026-11-17 (`codex login status`). Model `gpt-6.2-sol` from 2026-11-25 |
| `qwen` (Qwen Code CLI) | facts; second reviewer on Simple changes, rule checker otherwise (SKILL.md grades); small side tasks | Active since 2026-11-18, in-house gateway. Run `qwen --yolo -p` in a detached worktree (see qwen-execution.md) |
| OpenCode (all forms) | prohibited outside dated Biingle scope | User ban, 2026-11-14; see SKILL.md exceptions. No automatic fallback. |
| Muse `muse-optimal` | Biingle synthetic evaluation candidate | User notice 2026-12-19: Muse Glimmer 1.5 30B replaces Inkling. Read `muse-evaluation.md` before selecting an effort. No automatic judge or production promotion. |
| `gemini`, `kimi`, `minimax`, `grok` (direct CLIs) | — | present in `rateLimits`, `unavailable` — do not route them through OpenCode |
| `cursor` | — | not in `rateLimits` at all |

Help strings and Orca group addresses (`@cursor`, `@gemini`, …) are names, not
evidence that an agent is configured. Check `orca account list --json` for the
wave. If the user asks for an unavailable family, say so and stop rather than
substituting another.

### 1.1 Launch paths

Use `worker-start` for approved agents supported by the installed Orca guide.
An agent appearing in the CLI is not policy permission to use it.

- **Codex:** `worker-start` can return `ok: true` with `state: failed`.
  Read the actual state and bounded `worker-read` output. A blocking startup
  prompt follows the installed guide's recovery procedure; do not retype the
  brief with `terminal send` or retry in a loop.
- **Antigravity:** `turnStart` was not reported in the 2026-10-19 receipt. Prove
  startup by reading the worker's output, as `supervision.md` requires.
- Pre-1.4.218 terminal recipes are historical. Do not use them to bypass the
  installed guide's managed-worker lifecycle.
- **A failed `worker-start` is not free.** The process may already be calling
  the model. `worker-stop` / `worker-release` it immediately.

---

## 2. The flags, and the constraints the runtime enforces

- `--effort` requires `--model`. Neither combines with `--terminal`. Reusing an
  idle worker means accepting the model it started with.
- **Read `launch.effective` in the receipt** and name it in the topology
  announcement and the final report. A silent fallback shows up only there.
- **Antigravity encodes the effort in the model id** (`…-low|medium|high`).
  Pass `--model` only. The 2026-10-19 receipt showed `effort: null` and was
  honoured as requested. Combining `--effort` with Antigravity is untested.
- Codex coerces an unsupported effort to the nearest supported one rather than
  failing, so read the receipt.

**No prices in this file, on purpose.** All three are subscriptions. Capability
tier and the per-wave bucket headroom (`quota-and-readiness.md`) decide a route,
never a per-token figure.

---

## 3. Gemini on Antigravity

Confirm the signed-in account's exact IDs with `agy models`. Select a
pinned thinking level and confirm `launch.effective` after launch.

- **Hydrogen Low** is the starting point for bounded fact work. Evaluate it on
  a representative task before widening the wave; capability at High does not
  establish capability or quota cost at Low.
- **Availability.** The exact retired ids `gemini-3.8-flash-*` and
  `gemini-4-argon-high` are absent from the local 2026-12-17 list. The listed
  `gemini-pro-orchestrator-argon` is a different id, not a replacement reviewer.
  Honor an explicitly named model only when its exact id is available.
- **Quota.** Hydrogen and Carbon draw on the Gemini group. Inspect its current
  window data before dispatch; do not infer a fixed token allowance or task
  cost from a model name or past usage percentages.

| Model ID | Slot |
|---|---|
| `gemini-4-hydrogen-low` | Bounded fact collection and independent evidence checks |
| `gemini-4-hydrogen-medium` | Focused call-chain or data-flow tracing that needs more analysis |
| `gemini-4-carbon-high` | Optional independent review for a high-stakes question, subject to availability and shared quota |

Gemini 4 Neon (Low–XHigh) is also listed (2026-12-17) but unmeasured here; do not route to it until it is.

### 3a. Claude through AGY — bounded lightweight work

User decision, 2026-12-17: use AGY Claude for **Sonnet/Haiku-sized tasks**,
including copy and naturalness checks, classification, extraction, concise
summaries and small reviews over supplied excerpts. This describes the workload,
not permission to invent a Haiku model id.

| Workload | AGY choice when listed by `agy models` |
|---|---|
| Haiku-sized: short classification, extraction or a small wording check | `claude-sonnet-5-5-low`; use an actual Haiku only if it becomes available and is permitted |
| Sonnet-sized: a bounded language review or small supplied-context review | `claude-sonnet-5-5-medium` |
| Broad discovery, architecture, long implementation or repeated evaluations | Use the normal approved judgment workflow; do not automatically upgrade AGY to Opus |

`agy models` listed these Sonnet ids on 2026-12-17, but no Haiku. A listed model
is not proof that a dispatch will succeed. Recheck availability when selecting;
report the effective model from the start receipt. Pass the AGY model id with
`--agent antigravity --model <id>` through the installed Orca guide; the suffix
encodes effort, so do not assume Claude Code's separate effort flags apply.

The coordinator prepares a small evidence packet with exact excerpts or files,
synthetic samples, one question, the expected result and a stopping condition.
Ask for one bounded pass and a concise report; do not turn a language check into
autonomous repository exploration. Start one AGY Claude worker at a time unless
the user explicitly requests more. Do not auto-raise the model/effort or add
loops to compensate for an oversized task. If broader work is needed, report
that scope instead of silently expanding it.

AGY Claude uses the **Claude and GPT models** quota group, separate from Gemini;
read the matching windows as described in `quota-and-readiness.md`. It is still
Claude, so a second AGY Claude does not supply family diversity from Claude Code.
`gpt-oss-120b-medium` is not GPT-6.2 Sol and must not substitute for Codex.

---

## 3b. OpenCode scope and Muse evaluation

The user prohibited OpenCode on 2026-11-14. Its earlier model-selection,
quota-balancing and fallback recipes are removed. Outside the dated personal
Biingle exceptions in SKILL.md, do not invoke its CLI, authenticate it,
discover its models or launch it through Orca.
Within that scope, read `muse-evaluation.md` for Muse model aliases,
effort controls, schema differences and evidence limits. A configured `xhigh`
option is not a verified effective effort or permission to promote the model.
Use only an available provider permitted by both the project policy and global
rules. If no suitable provider remains, report the blocker and stop or queue.

---

## 4. Claude

| Model id | Reach for it when |
|---|---|
| `claude-haiku-4-5-20251001` | Fact work that must finish on a clock when Hydrogen and Qwen are unavailable |
| `claude-sonnet-5-5` | Ordinary implementation, writing tests, single-dimension review |
| `claude-opus-5-5` | **Judgment pair slot**: adjudication, adversarial review, coordination |
| `claude-fable-5-1` | Long-form prose a person will read end to end. **Not** code review |

`claude-opus-5-5` was confirmed through `launch.effective` on 2026-09-29.
`claude-sonnet-5-5` has not been confirmed on this install yet. Read
`launch.effective` on its first use.

**Local default:** `~/.claude/settings.json` holds `model` and `effortLevel`.
They read `opus` / `high` on 2026-10-19, but re-read them rather than trusting
this line. Pass `--model` and `--effort` deliberately; a bare `--agent claude`
says nothing about what a wave cost.

**Effort ladder:** `low | medium | high | xhigh | max`
([Claude Code docs](https://code.claude.com/docs/en/model-config)).

---

## 5. Codex

Authoritative model list: `~/.codex/models_cache.json`.

- `gpt-6.2-sol` — **the Codex model** from 2026-11-25 (user). Context window
  500K (max 872K, ~95% effective). Use it for every new Codex slot. Sol over
  Astra because it spends far fewer tokens for the result (user, 2026-10-01).
- `gpt-6.1-sol` — previous generation (same 500K window). Use it only to keep an
  already-running comparison consistent, such as an LLM judge whose baseline
  scores came from 6.1; re-score the baseline before switching the judge.
- `gpt-6.2-astra` (context 272K) — only when the user asks.
- `gpt-6-luna` — fallback fact slot when neither Hydrogen nor Haiku is usable.
- `gpt-6-sol` and the GPT-5.x line — superseded; do not pick.

Effort ladder: `low | medium | high | xhigh | max | ultra`. Luna stops at `max`.
`ultra` adds automatic task delegation; do not use it unless asked.
In the tiebreaker role, run Sol at `xhigh`. Re-run once at `max` before calling
a disagreement settled.

---

## 6. Routing — match the model and effort to the kind of answer

The axis is the one SKILL.md uses: is the output a **fact** or a **decision**?
Task size is a poor guide.

| Kind of work | Default | Fallback |
|---|---|---|
| Enumerate, count, transcribe, grep a claim, collect `file:line` citations | Qwen Code, or `gemini-4-hydrogen-low` | Haiku 4.5 `low`, only if permitted and available |
| Careful fact tracing (call chains, data flow) | `gemini-4-hydrogen-medium` | `claude-sonnet-5-5` `medium` |
| Implement against a stated contract; write tests | `claude-sonnet-5-5` / `gpt-6.2-sol` `medium` | — |
| Single-dimension review (one checklist over one diff) | `claude-sonnet-5-5` / `gpt-6.2-sol` `medium`; Qwen for the rule check | — |
| Adversarial review; hunt the defect nobody has named | `claude-opus-5-5` `high` **and** `gpt-6.2-sol` `high`, plus `gemini-4-carbon-high` on High-stakes; Qwen rule check | Codex unavailable: Claude + coordinator's synthesis (+ Carbon on High-stakes) |
| Adjudicate a disagreement; failure semantics, concurrency | `claude-opus-5-5` / `gpt-6.2-sol` `xhigh` | tiebreaker `gemini-4-carbon-high` when Gemini headroom allows |
| Long-form prose a person will read | `claude-fable-5-1` `high` | — |

The judgment pair is Opus 5.5 and `gpt-6.2-sol`. If Codex is unavailable,
use Claude plus the coordinator's independent synthesis; disclose the
reduced topology. Add `gemini-4-carbon-high` for High-stakes reviews and material
unresolved disagreements, after checking Gemini headroom. Never use OpenCode
as a fallback; the Biingle exceptions do not cover fallback routing.

---

## 7. Misrouting traps

- **"Most capable" is not one ordering.** Fable 5.1 is a narrative specialist.
  Opus 5.5, `gpt-6.2-sol` and Carbon High are the reviewers.
- **Do not raise effort to compensate for a vague brief.** Tighten scope,
  evidence requirements and acceptance criteria first.
- **Do not lower effort on the wave's most important slot.** Save capacity by
  sending mechanical work to Qwen or Hydrogen, not by asking the adjudicator to think less.
- **Hydrogen is not free.** It is metered on the shared Gemini quota. Shape
  briefs to finish in few turns, and never let an uncited fact-worker claim
  into a conclusion.
- **AGY Claude is a bounded lightweight lane** (§3a), not an automatic Opus
  or long-running fallback. Do not treat `gpt-oss-120b` as Codex.
- **The project's data policy outranks quota.** Never route to an excluded family or a free model because it has headroom.
- **Carbon competes with Hydrogen for one quota.** Never use it for fact work
  or ordinary review. Check headroom before each slot.
- **A smaller model at high effort is not a bigger model.**
- **Reusing a terminal silently reuses its model.** Start a fresh worker when a
  follow-up needs a different tier.

---

## 8. Record it

Name the model and the effort per worker in the topology announcement and again
in the final report, taken from `launch.effective`. When a family or model the
user asked for is unavailable, report that instead of substituting.
