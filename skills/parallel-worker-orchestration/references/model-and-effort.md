# Choosing the model and the reasoning effort for a worker

Loaded when a wave launches a fresh worker. SKILL.md routes by **family**
(Claude, Gemini on Antigravity, Qwen Code, and Codex); this
file is the tier below it — which
model inside the family, and how hard it should think.

Everything here is either measured on this machine or cited. Re-verify §1
before a wave: accounts, subscriptions and defaults change, and a routing table
that has drifted is worse than none.

---

## 1. Which agents actually exist here

Families decided by the user on 2026-10-19 and 2026-11-20:

| Agent id | Role | State on this machine |
|---|---|---|
| `claude` | judgment | 1 account, active; `worker-start` works (Orca `1.4.216`+) |
| `antigravity` | Hydrogen Low for bounded facts and Carbon High for optional independent judgment | `agy` 1.5.21 listed both IDs on 2026-12-02. Confirm dispatch via the Orca receipt and worker output. |
| `codex` | judgment, cross-review | `gpt-6.1-sol`; active |
| `qwen-code` | narrow, checkable facts only, shared with Hydrogen; no quota | `qwen` 0.28.0, model `qwen-optimal` through the company gateway, `tools.approvalMode: yolo` (measured 2026-11-20). `worker-start --agent qwen-code --spec-file … --worktree current` started it (2026-11-20, Orca 1.4.262; launch command `qwen --approval-mode yolo`). The id is `qwen-code`: `--agent qwen` returns `agent_unconfigured`. Brief rules and completion check: `qwen-execution.md` |
| `gemini`, `kimi`, `minimax`, `grok` (direct CLIs) | — | present in `rateLimits`, `unavailable` |
| `cursor` | — | not in `rateLimits` at all |

Help strings and Orca group addresses (`@cursor`, `@gemini`, …) are names, not
evidence that an agent is configured. Check `orca account list --json` for the
wave. If the user asks for an unavailable family, say so and stop rather than
substituting another.

### 1.1 Launch paths

On Orca `1.4.218`+ use `worker-start` for claude, codex, antigravity and
qwen-code.

- **Qwen Code:** `--agent qwen-code`, with no `--model` or `--effort`. The
  brief was not submitted on its own on 2026-11-20: once the Qwen prompt is
  up, submit it once with `orca terminal send --enter`. When `worker-start`
  fails, use the low-level fallback in `qwen-execution.md`.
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

**No prices in this file, on purpose.** Claude, Antigravity and Codex are
subscriptions, and Qwen has no usage quota. Capability
tier and the per-wave bucket headroom (`quota-and-readiness.md`) decide a route,
never a per-token figure.

---

## 3. Gemini on Antigravity

Confirm the signed-in account's exact IDs with `agy models`. Select a
pinned thinking level and confirm `launch.effective` after launch.

- **Hydrogen Low** is the starting point for bounded fact work formerly handled
  by 3.8 Flash. Google's Terminal-Bench 4.1 comparison reports 57% versus Flash's
  18.2% using Hydrogen **High**. Evaluate Low on a representative task before
  widening the wave. [Google's Hydrogen announcement](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/)
- **Availability.** Google's current plan matrix lists Flash and Argon under
  Enterprise. Hydrogen Low and Carbon High appeared locally on 2026-12-02.
  Honor an explicitly named model when its exact ID is available.
  [Antigravity model matrix](https://antigravity.google/docs/models)
- **Quota.** Hydrogen and Carbon share the Gemini quota on paid Pro. The local
  account drew down its quota faster with Hydrogen than with 3.8 Flash in the
  operator's observation on 2026-12-02. Check current headroom and task cost.
  Google does not publish a fixed quota conversion.
  [Antigravity plans](https://antigravity.google/docs/plans)

| Model ID | Slot |
|---|---|
| `gemini-4-hydrogen-low` | Bounded fact collection and independent evidence checks |
| `gemini-4-hydrogen-medium` | Focused call-chain or data-flow tracing that needs more analysis |
| `gemini-4-carbon-high` | Optional independent review for a high-stakes question, subject to availability and shared quota |

For Claude and Codex slots, use the distinct worker families in SKILL.md.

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

- `gpt-6.1-sol` — **the Codex model.** Use it for every Codex slot. The user
  decided on 2026-10-01 that it spends far fewer tokens than Astra for the
  result.
- `gpt-6-astra` — only when the user asks.
- `gpt-6-luna` — fallback fact slot when neither Hydrogen nor Haiku is usable.
- `gpt-6-sol` and the GPT-5.x line — superseded; do not pick.

Effort ladder: `low | medium | high | xhigh | max | ultra`. Luna stops at `max`.
In the tiebreaker role, run Sol at `xhigh`. Re-run once at `max` before calling
a disagreement settled.

---

## 6. Routing — match the model and effort to the kind of answer

The axis is the one SKILL.md uses: is the output a **fact** or a **decision**?
Task size is a poor guide.

| Kind of work | Default | Fallback |
|---|---|---|
| Enumerate, count, transcribe, grep a claim, collect citations | Qwen Code for permitted bulk work; `gemini-4-hydrogen-low` for bounded assignments or independent checks | Qwen Code alone when the Gemini bucket is out, then Haiku 4.5 `low` |
| Careful fact tracing (call chains, data flow) | `gemini-4-hydrogen-medium` | `claude-sonnet-5-5` `medium` |
| Implement against a stated contract; write tests | `claude-sonnet-5-5` / `gpt-6.1-sol` `medium` | — |
| Single-dimension review (one checklist over one diff) | `claude-sonnet-5-5` / `gpt-6.1-sol` `medium` | — |
| Adversarial review; hunt the defect nobody has named | `claude-opus-5-5` `high` | add `gemini-4-carbon-high` on high-stakes reviews |
| Adjudicate a disagreement; failure semantics, concurrency | `claude-opus-5-5` `xhigh` | tiebreaker `gemini-4-carbon-high` |
| Long-form prose a person will read | `claude-fable-5-1` `high` | — |

The judgment pair is Opus 5.5 and `gpt-6.1-sol`. Add Carbon High for a
high-stakes review or a material disagreement when the model and shared Gemini
quota are available. Otherwise, re-run the weaker review once at higher effort
and put any remaining disagreement to the user.

---

## 7. Misrouting traps

- **"Most capable" is not one ordering.** Fable 5.1 is a narrative specialist.
  Opus 5.5 and Carbon High are the reviewers.
- **Do not raise effort to compensate for a vague brief.** Tighten scope,
  evidence requirements and acceptance criteria first.
- **Keep the required judgment depth.** Give approved bulk discovery to Qwen
  and limit Hydrogen to bounded, verifiable assignments.
- **Measure Hydrogen headroom before increasing concurrency.** Check quota
  around a representative task and confirm material claims directly.
- **Qwen has no quota, but its output quality is poor** (user, 2026-11-20). Narrow, checkable
  fact work only — never implementation, demos, design or judgment
  (`qwen-execution.md`). A Qwen-only fact is not evidence for a conclusion
  until Hydrogen or the coordinator confirms it at `file:line`.
- **Do not pick Claude or GPT models inside Antigravity** (§3).
- **The project's data policy outranks quota.** Never route to an excluded family or a free model because it has headroom, and Qwen's lack of quota does not override a policy that excludes it.
- **Carbon shares Gemini quota with Hydrogen.** Reserve it for a material
  judgment assignment and check headroom for both uses.
- **A smaller model at high effort is not a bigger model.**
- **Reusing a terminal silently reuses its model.** Start a fresh worker when a
  follow-up needs a different tier.

---

## 8. Record it

Name the model and the effort per worker in the topology announcement and again
in the final report, taken from `launch.effective`. When a family or model the
user asked for is unavailable, report that instead of substituting.
