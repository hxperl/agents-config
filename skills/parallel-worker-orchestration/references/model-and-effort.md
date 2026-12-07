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

## 1. Which agents actually exist here

Families decided by the user on 2026-10-19:

| Agent id | Role | State on this machine |
|---|---|---|
| `claude` | judgment (default pair) | 1 account, active; `worker-start` works (Orca `1.4.216`+) |
| `antigravity` | facts via Gemini 3.8 Flash; scarce tiebreaker via Gemini 4 Argon High | Google AI Pro, annual plan. `agy` 1.4.2 at `~/.local/bin/agy`. `worker-start --agent antigravity --model gemini-3.8-flash-medium` reached `ready`, and `worker_done` settled `succeeded` (2026-10-19, Orca 1.4.224) |
| `codex` | judgment (default pair), default implementer | Active again since 2026-11-17 (`codex login status`). Model `gpt-6.2-sol` from 2026-11-25 |
| `qwen` (Qwen Code CLI) | regular second reviewer; small side tasks | Active since 2026-11-18, in-house gateway. Run `qwen --yolo -p` in a detached worktree (see qwen-execution.md) |
| OpenCode (all forms) | prohibited | User ban, 2026-11-14. No execution, discovery, authentication or fallback. |
| `gemini`, `kimi`, `minimax`, `grok` (direct CLIs) | — | present in `rateLimits`, `unavailable` — do not route them through OpenCode |
| `cursor` | — | not in `rateLimits` at all |

Help strings and Orca group addresses (`@cursor`, `@gemini`, …) are names, not
evidence that an agent is configured. Check `orca account list --json` for the
wave. If the user asks for an unavailable family, say so and stop rather than
substituting another.

### 1.1 Launch paths

On Orca `1.4.218`+ use `worker-start` only for approved claude, codex and antigravity workers.

- **Codex:** after `worker-start`, read the screen. If the "Update available"
  menu is up, pick Skip (Down, Enter) and send the brief with
  `orca terminal send --enter` (enaible/AGENTS.md). `worker-start` can return
  `ok: true` with `state: failed`. Read `result.state`; never retry in a loop.
- **Antigravity:** `turnStart` was not reported in the 2026-10-19 receipt. Prove
  startup by reading the worker's output, as `supervision.md` requires.
- Below Orca `1.4.217`, Codex needs the low-level `terminal create` +
  `dispatch --inject` path (see the Orca orchestration guide).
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

`agy models` lists the models; re-read it after an `agy update`. The research
below was done on 2026-10-19 by two independent workers (Claude Opus 5.5 and
Gemini 4 Argon High), and the sources agreed.

**Gemini 3.8 Flash.** Released 2026-09-02, GA. Google calls it "our most
intelligent workhorse model". Specs: 1M input context, 65,536-token output.

- Strengths: fast, about 86–160 output tok/s (OpenRouter, Artificial Analysis).
- Weaknesses: very verbose. Terminal-Bench 4.0 is only about 19–20%
  ([Vals](https://www.vals.ai/benchmarks/terminal-bench-4)), against about 65%
  for Opus 5.5.
- Use it for **narrow, checkable** tasks only: grep, count, transcribe, cite.
  Never open-ended agentic work or judgment.

**Gemini 4 Argon.** API GA 2026-10-13. Google calls it a "frontier model for
real-world coding … and cyber defense". Specs: 1M unified input+output window.

- Strengths:
  - DeepSWE v1.1 77.9% and CWE-bench 68% (Google).
  - Lowest reported hallucination rate: 15% on AA-Omniscience.
- Weaknesses:
  - Terminal-Bench 4.0 about 57%, behind Opus and Sonnet 5.5.
  - Slow: about 37–46 tok/s, and the model card lists "occasional slowness or
    timeout". The 2026-10-19 research task took about 20 minutes, against
    about 4 for Opus.
- One third-party trial used it as an adversarial reviewer
  ([tkakkie/ribbitto#1041](https://github.com/tkakkie/ribbitto/issues/1041)):
  it made complementary finds, had zero false positives, and missed some
  defects. That is a small sample.

**Suffixes are thinking levels** (Antigravity models docs):
- `LOW`: high-throughput, low complexity.
- `MEDIUM`: the default; balanced.
- `HIGH`: deep multi-step reasoning, verification.
- No token budget per level is published. `MINIMAL` is unsupported.
- Always pin the suffix. Argon's agy default is reported inconsistently.

**Quota (Google AI Pro)** — no numbers are published:
- "Gemini Models": 5-hour refresh up to a weekly cap. Flash uses it.
- "Gemini 4 Argon": **weekly-only**, separate. One research task used **14%**.
- "Claude and GPT models": a separate bucket.

| Model id | Slot |
|---|---|
| `gemini-3.8-flash-low` | bulk fact collection: one grep, one transcription, counting |
| `gemini-3.8-flash-medium` | fact collection across several files; citation sweeps; reconciling counts |
| `gemini-3.8-flash-high` | careful fact tracing (call chains, data flow). Escalate to Sonnet 5.5 if it stalls |
| `gemini-4-argon-high` | tiebreaker between Claude and Codex; third independent voice on high-stakes diagnosis or review |
| `gemini-4-argon-low`/`-medium` | not used — they spend the scarce Argon bucket without the judgment depth |

Antigravity also serves `claude-opus-5-5-*`, `claude-sonnet-5-5-*` and
`gpt-oss-120b-medium`. **Do not pick them.**
- The Claude models duplicate our Claude family.
- `gpt-oss-120b` is an open-weight model. It is **not** GPT-6.2 Sol, so it does
  not replace Codex.

---

## 3b. OpenCode is disabled

The user prohibited OpenCode on 2026-11-14. Its earlier model-selection,
quota-balancing and fallback recipes are removed. Do not invoke its CLI,
authenticate it, discover its models or launch it through Orca.
Use only an available provider permitted by both the project policy and global
rules. If no suitable provider remains, report the blocker and stop or queue.

---

## 4. Claude

| Model id | Reach for it when |
|---|---|
| `claude-haiku-4-5-20251001` | Fact work that must finish on a clock when Flash is unavailable |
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
- `gpt-6-luna` — fallback fact slot when neither Flash nor Haiku is usable.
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
| Enumerate, count, transcribe, grep a claim, collect `file:line` citations | `gemini-3.8-flash-low`/`-medium` | Haiku 4.5 `low`, only if permitted and available |
| Careful fact tracing (call chains, data flow) | `gemini-3.8-flash-high` | `claude-sonnet-5-5` `medium` |
| Implement against a stated contract; write tests | `claude-sonnet-5-5` / `gpt-6.2-sol` `medium` | — |
| Single-dimension review (one checklist over one diff) | `claude-sonnet-5-5` / `gpt-6.2-sol` `medium`, plus Qwen | — |
| Adversarial review; hunt the defect nobody has named | `claude-opus-5-5` `high` **and** `gpt-6.2-sol` `high`, plus Qwen | Codex unavailable: Claude + Qwen + coordinator's synthesis; Argon only on high-stakes reviews |
| Adjudicate a disagreement; failure semantics, concurrency | `claude-opus-5-5` / `gpt-6.2-sol` `xhigh` | tiebreaker `gemini-4-argon-high` only when policy and quota allow |
| Long-form prose a person will read | `claude-fable-5-1` `high` | — |

The judgment pair is Opus 5.5 and `gpt-6.2-sol`. If Codex is unavailable,
use Claude plus Qwen plus the coordinator's independent synthesis; disclose the
reduced topology. Add `gemini-4-argon-high` only for a material unresolved disagreement
or high-stakes review, after checking policy and quota. Never use OpenCode.

---

## 7. Misrouting traps

- **"Most capable" is not one ordering.** Fable 5.1 is a narrative specialist.
  Opus 5.5 and Argon High are the reviewers.
- **Do not raise effort to compensate for a vague brief.** Tighten scope,
  evidence requirements and acceptance criteria first.
- **Do not lower effort on the wave's most important slot.** Save capacity by
  sending mechanical work to Flash, not by asking the adjudicator to think less.
- **Flash is fast, not free.** It is metered on the Gemini buckets. Shape briefs
  to finish in few turns, and never let an uncited Flash claim into a
  conclusion.
- **Do not pick Claude or GPT models inside Antigravity** (§3).
- **The project's data policy outranks quota.** Never route to an excluded family or a free model because it has headroom.
- **Argon is weekly-only and slow.** Never use it for fact work or ordinary
  review. Check its bucket before each slot.
- **A smaller model at high effort is not a bigger model.**
- **Reusing a terminal silently reuses its model.** Start a fresh worker when a
  follow-up needs a different tier.

---

## 8. Record it

Name the model and the effort per worker in the topology announcement and again
in the final report, taken from `launch.effective`. When a family or model the
user asked for is unavailable, report that instead of substituting.
