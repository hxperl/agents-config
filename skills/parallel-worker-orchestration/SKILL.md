---
name: parallel-worker-orchestration
description: >-
  Coordinate a user request through a dynamically sized pool of supervised Orca
  workers, including any requested mix such as three Codex workers and two
  Claude workers, then collect and synthesize their results. Use when the user
  asks to run work in parallel, delegate to multiple workers or agents, have
  Claude, Codex, and Gemini independently investigate or implement
  something, make agents review or debate each other's results, or use a
  master/coordinator to reach a consensus — in any language, and whether the
  ask names the families and counts explicitly or only says "split this up".
  Do not trigger for an ordinary single-agent task merely because it could
  theoretically be parallelized.
---


# Parallel Worker Orchestration

Act as the master coordinator by default. Convert the user's request into a
task graph, provision the required number and mix of Orca workers, supervise
their dispatches, and return one evidence-backed result. Do not make the user
manually create terminals, tasks, or dispatches.

## Global security override (user decision, 2026-11-14)

OpenCode is prohibited on every project: `opencode`, `opencode2`, OpenCode
Go/Zen, Orca OpenCode workers, and routing any provider through OpenCode.
Do not execute it for model discovery, authentication, smoke tests, reviews,
fallback or quota recovery. An older project allow-list, a remaining historical
example, or a local installation does not grant an exception. Only an explicit
user reversal or the dated scoped exceptions below can change this rule. When approved providers are unavailable,
report the limitation and stop or queue; never route around the ban.

### Scoped exceptions: personal Biingle only

The user's 2026-12-18 and 2026-12-19 instructions authorize the following
only for personal Biingle, with the same scope recorded in its AGENTS.md:

- Confirmed free OpenCode models for remaining Biingle work; verify the exact
  model and zero price, with no paid fallback, top-up or additional billing.
- Configure Muse in OpenCode and compare it on bounded synthetic tasks against
  Qwen and confirmed free models. This does not authorize Qwen through OpenCode.
  Qwen comparisons keep their direct gateway or Qwen Code route.
- Send no credentials, real health records or real conversations to model
  comparisons. Keep inputs minimal and synthetic. Neither exception applies
  to other projects or promotes Muse into required judge/production slots.

For Muse effort levels, capability evidence and comparison limitations, read
`references/muse-evaluation.md` before selecting it.

Never print raw repository/account inventories or credential-bearing URLs.
Process discovery responses privately and emit only required allowlisted fields.
Do not copy tokens, passwords, private keys, private health records or real chat
data into logs, reports or worker briefs. Check Git HTTPS URLs for userinfo
without printing their values; do not change unrelated credentials or revoke
tokens without separate authority.

## Mandatory startup

1. Read and follow the available `orchestration` skill before taking any Orca
   action. Load the installed CLI's version-matched guide as that skill directs.
2. Check that the Orca runtime is ready.
3. Use real Orca terminals and orchestration state. Never substitute an
   in-process subagent, generic collaboration tool, or untracked terminal
   prompt.
4. If Orca cannot run, report the exact error and stop. Do not silently switch
   coordination systems or guess unsupported commands.
5. Apply explicit user and project restrictions to each worker's provider and inputs.
6. Announce the selected topology and worker assignments briefly, including
   one line summarizing the approved providers and relevant input restrictions, then
   start. Do not ask for confirmation when the user's request already
   authorizes parallel workers.

CLI flags change between Orca versions. Do not copy commands from this skill or
memory. Derive every command from the version-matched orchestration guide.

## Scope worker access

Use the worker families the user requested and share only the files, diffs and context each assignment needs. Follow any explicit project or user restrictions. If a requested provider conflicts with an existing restriction, resolve that conflict before sending restricted material. A missing policy header does not delay an explicitly authorized assignment. Ask only when a specific data transfer or provider permission is genuinely unclear.

OpenCode is prohibited globally, including Go, Zen, wrappers and fallback,
except for the dated personal Biingle scope above. Do not infer any broader permission.

## Preserve the user's authority

Parallel execution changes how work is performed, not what is authorized.

- A request to inspect, review, diagnose, compare, or recommend is read-only.
- A request to change or build may modify only the requested scope.
- Do not create Jira tickets, branches, commits, pushes, PRs, comments, or
  external writes unless the request authorizes them.
- Do not resolve review conversations unless the user explicitly requests it;
  resolution normally belongs to the reviewer.
- Apply all repository rules and relevant project skills to every worker task.

For read-only repository work, the user's current worktree and index are an
immutable evidence source. Workers must never run `git checkout`, `git switch`,
`git reset`, `git restore`, or `git stash` there. Put exact-head inspection and
tests in a unique isolated Orca worktree or a `/tmp` tree created with
`git archive`. Capture `git status --porcelain=v1` before dispatch and audit it
after every worker. If a worker mutates the current worktree, stop it, discard
its result, restore only worker-created changes, and rerun the task in
isolation.

## Verify repository freshness before dispatch

For every repository-backed task, establish the evidence baseline before
workers investigate or edit:

1. Refresh remotes non-destructively with pruning and record the exact remote
   refs and SHAs relevant to the request. Do not pull into or rewrite a user's
   dirty worktree.
2. For PR work, retrieve current PR base/head metadata after the refresh and
   require workers to compare those exact refs.
3. Do not equate `origin/main`, a merge-base, a cached worktree, a backup
   snapshot, or previously collected environment data with the current target.
   For stacked PRs, snapshot repositories, generated data, and environment
   comparisons, verify the actual current source environment and collection
   time independently.
4. Put the verified refs, SHAs, source environment, and any collection timestamp
   in every worker task. If these cannot be verified, mark freshness as blocked
   and prohibit workers from presenting conclusions as current.
5. During synthesis, audit each report's baseline. Multiple workers using the
   same stale or unverified baseline are correlated duplicates, not independent
   confirmation; rerun the comparison with current evidence before answering.

## Choose the topology

Honor an explicit worker count, agent choice, topology, or worktree request.
Do not normalize a requested mix into one Claude and one Codex. For example,
`Codex 3 + Claude 2` means five worker terminals and five initial assignments,
unless the user explicitly assigns some of them as reviewers or masters.

### Summoning rules

These decide which families to spawn when the user leaves the mix flexible.
They are independent of which agent is coordinating; determine the coordinator's
own family first, then apply them in order. Rule 1 outranks every other rule
here, and none of them may reduce an explicit worker count.

The worker families on this machine (user decisions 2026-10-19 → 2026-11-25):

- **Claude** (`--agent claude`) and **Codex** (`--agent codex`) are the default
  judgment pair. Codex came back on 2026-11-17 (`codex login status`); it is the
  default **implementer** for large work, Claude workers review and implement the
  independent second version. If Codex fails readiness, retry once later before
  reporting it unavailable.
- **Codex model = `gpt-6.2-sol`** from 2026-11-25 (verified in
  `~/.codex/models_cache.json` and a live smoke call). Context window **500K**
  (max 872K, ~95% effective); efforts `low | medium | high | xhigh | max | ultra`
  (`ultra` = automatic task delegation; do not use unless asked). `gpt-6.1-sol`
  is now "previous generation": use it only to keep an already-running
  comparison series consistent (for example an LLM judge that scored the
  baseline). `gpt-6.2-astra` (context 272K) only on request.
  Non-interactive form: `codex exec --skip-git-repo-check -s read-only|workspace-write
  -m gpt-6.2-sol -c model_reasoning_effort=high "<brief>" < /dev/null > out 2>&1`.
- **Gemini 4 Hydrogen Low** (`--agent antigravity --model
  gemini-4-hydrogen-low`; `-medium` for careful tracing) does bounded fact
  collection and independent evidence checks. The retired
  `gemini-3.8-flash-*` and `gemini-4-argon-high` ids are absent from the current
  `agy models` list (checked 2026-12-17); do not dispatch them.
- **Gemini 4 Carbon High** (`--agent antigravity --model gemini-4-carbon-high`)
  is the third independent voice on high-stakes reviews and diagnoses, and the
  tiebreaker when Claude and Codex, or Claude and the coordinator, disagree on
  a point that matters. It draws on the shared Gemini quota with Hydrogen;
  on 2026-12-07 one Carbon review exhausted it before `worker_done`, so check
  headroom before each Carbon slot.
- **Qwen Code is active** (restored 2026-11-18; model `qwen-optimal` = Qwen4-35B-A3B since 2026-12-05, `qwen3.8-27b` retired). Its review role depends on the
  grade of the change (see "Size the review to the change" below): the second
  reviewer on Simple changes, a rule checker on Normal and High-stakes ones
  (user, 2026-11-19 / 2026-11-23, revised 2026-12-07). Run it as `qwen --yolo -p "<brief> 결과를 <report>.md 에 써라(그 파일 외 쓰기 금지)"`
  in a detached review worktree; no heavy test suites. It is also first choice
  for small side tasks. The real dispatch is the readiness check; do not add a
  separate smoke call. If it fails, use an approved available fallback only
  when the task permits substitution, and switch back when Qwen recovers.
  See `references/qwen-execution.md` and `qwen-verifier-loop.md`.
- **AGY Claude is allowed for Sonnet/Haiku-sized work** (user, 2026-12-17):
  bounded copy/naturalness reviews, classification, extraction, summaries and
  small, supplied-context reviews. Prefer an available AGY Sonnet at Low or
  Medium; do not automatically select Opus or assign broad repository discovery,
  long autonomous implementation or repeated evaluation loops. Prepare the
  excerpts and samples before dispatch. See `references/model-and-effort.md`
  section 3a for model availability and `references/quota-and-readiness.md` for
  the separate Claude/GPT bucket. AGY Claude is still the Claude family; it
  does not count as independent model-family diversity from Claude Code.
- `gpt-oss-120b` does not replace Codex. Do not select it as that substitute.
- **OpenCode is prohibited** (user, 2026-11-14), except for the dated Biingle scope above. It is not a judgment,
  fact-collection, Carbon or unavailable-provider fallback. Do not run its CLI.
- **Free and data-sharing models** (including `*-free`, `big-pickle`,
  and `*-contributor*` candidates) may retain or train on prompts. Verify the
  selected service's terms and use it only where project data policy allows.
  The user's data-sharing default (2026-11-06) bans company input. This is
  not provider permission: the later OpenCode ban still applies outside the
  dated Biingle exceptions. Do not infer retention or training terms solely
  from zero price; check the selected service's current terms.

1. **An explicit request wins outright.** A named family or count is preserved
   exactly. If a requested family is unavailable, say so and stop; never
   substitute a different one.
2. **Never spawn the coordinator's own family for diversity alone.** Diversity
   means a family the coordinator is not. Add a same-family worker only when
   the user asks for it or same-family replication is itself the point. When
   the coordinator is Claude, the judgment slot is Codex. If Codex is
   unavailable, use Claude plus Qwen plus the coordinator's independent
   synthesis and disclose the reduced topology; never substitute OpenCode.
3. **The default flexible pool is one Claude worker plus one Codex worker for
   judgment, plus Qwen and Gemini 4 Hydrogen Low workers for any separable
   fact collection.** Reviews are sized by grade (below). The coordinator is
   outside this count. Never invent duplicate work merely to fill a slot.
4. **Bulk goes to Qwen, bounded checks to Hydrogen.** Qwen has no usage quota,
   so high-volume grep, citation and count work goes there first. Hydrogen Low
   is metered against the shared Gemini quota: check it per wave, and keep
   headroom for any Carbon slot.
5. **Decompose before fact fan-out.** Give each fact worker one concrete
   question, one repository or subsystem, a bounded file set, and only the
   verified evidence it needs. The coordinator or a judgment worker sets the
   boundaries and acceptance criteria first and confirms material claims at
   `file:line` before they are integrated.
6. **Reserve the judgment families for judgment.** Claude, Codex and Carbon
   slots go to the highest-value role in the wave — independent review,
   adjudication, or the synthesis input the coordinator leans on hardest. Do
   not spend one on work rule 4 covers.
7. **Escalate rather than widen on a tie.** When the two judgment voices disagree and
   the answer matters, add one Gemini 4 Carbon High worker as the independent
   tiebreaker. Check Gemini headroom first; if it is low, re-run the weaker
   side once at a higher effort and put the remaining split to the user. More
   fact workers do not settle a disagreement about judgment.
8. **Degrade explicitly, never silently.** If a family fails readiness or its
   bucket is critical, report it, then fall back to another family for that
   slot and say so. Never quietly swap a family or drop a slot.

### Size the review to the change (user, 2026-12-07)

The coordinator grades every review or diagnosis before dispatch and states the
grade in the topology announcement. When unsure, use the higher grade.

| Grade | Typical change | Independent reviewers | Qwen's part |
|---|---|---|---|
| Simple | copy, l10n, config values, renames, small UI; the behaviour change is readable directly from the diff | Claude + Qwen | counts as the second reviewer; the coordinator confirms each finding at `file:line` before use |
| Normal | feature work that changes logic | Claude + Codex | rule check only (below) |
| High-stakes | security, crypto, auth, concurrency or state lifetime, remittance or payment, data deletion | Claude + Codex + Gemini 4 Carbon High | rule check only (below) |

**Rule check.** The coordinator lists the rules the change must keep (design
decisions, repository rules, invariants). Qwen returns one row per rule:
kept or broken, with the verbatim code line as evidence. It is a cheap
pre-filter, not an independent review, and a row is used only after the
coordinator confirms it.

Why (2026-12-07, `qwen-optimal` = Qwen4-35B-A3B, read-only, no tests): on four
seeded defects Qwen found 3 with correct severity and no false positives,
missing the one that needed a Future-lifetime trace; on a real crypto PR where
Gemini Carbon High and the coordinator confirmed 7 findings, Qwen found 0 and
made 2 wrong factual claims, while its five-rule compliance table was fully
correct. The Simple grade rests on the seeded result, not on a measured run of
simple PRs; revisit it after a few. Re-run both evaluations when the gateway's
model changes. Gemini 4 Neon is listed by `agy models` but unmeasured here.

### Route by the kind of work

Decide what kind of answer the task needs before choosing a provider. The
distinction is whether the output is a **fact** or a **decision**.

**Qwen Code and Gemini 4 Hydrogen Low — facts, by default.** Work whose result
can be checked by looking:

- enumerating or counting call sites, and reconciling two workers' differing counts
- grepping a specific claim to confirm or refute it
- reading a model, migration, or config and transcribing its columns, constraints,
  or keys verbatim
- checking whether a function has production callers, as opposed to definitions
  and tests only
- collecting `file:line` citations for a list that someone else will judge
- inventorying what exists: routes, indexes, fixtures, feature flags

Ask for citations and an explicit "not found" when it cannot find something.
Do not ask it to choose between options, and never let an uncited claim from it
into a conclusion.

**Claude and Codex (Carbon High on high-stakes work and as tiebreaker) — decisions.** Work whose result is a judgment:

- adjudicating a design trade-off, or two safe-but-different architectures
- deciding whether to reverse an earlier judgment
- choosing transaction boundaries, failure semantics, or concurrency guarantees
- reviewing whether a change is correct in intent rather than in form
- weighing evidence that two workers disagreed about

When a Qwen or Hydrogen result is the basis for one of these, it supplies the
evidence and the call stays with the coordinator or a judgment worker.

**Then pick the model and the effort, on the same axis.** Family is only half
the routing decision; omitting `--model`/`--effort` is a choice, not a neutral
default. Fact collection: Qwen Code (no `--model`/`--effort`; the gateway owns
its model) and Gemini 4 Hydrogen `low` (`medium` for careful tracing). Keep
both on narrow, checkable tasks, never open-ended agentic work. Ordinary implementation and
single-dimension review: Sonnet 5.5 or `gpt-6.2-sol` at `medium`. Adversarial
review or adjudication: Opus 5.5 at `high`/`xhigh` and `gpt-6.2-sol` at
`high`/`xhigh`; add `gemini-4-carbon-high` on high-stakes work and as tiebreaker. Fable 5.1 is a narrative
specialist, not the reviewer.

**Codex slots run on `gpt-6.2-sol`, not Astra** (Sol over Astra: user,
2026-10-01; 6.2 over 6.1: user, 2026-11-25). Raise Sol's effort before reaching
for Astra; use `gpt-6.2-astra` only on request. Never switch the model of an
LLM judge in the middle of a comparison: re-score the baseline with the new
judge first.

**Availability is measured, never inferred from a help string.** Check
`orca account list --json` without exposing account identifiers or credentials.
Only approved, non-prohibited families are candidates. Read Antigravity's
shared Gemini bucket before Hydrogen or Carbon slots. List approved Gemini models with `agy models` when necessary.
Outside the dated Biingle exceptions, do not run OpenCode discovery.
Do not use `rateLimits.opencodeGo` as a general routing input.
Report an unavailable approved family rather than silently substituting one.

`references/model-and-effort.md` has the Claude and Codex per-model tiers,
effort ladders, and misrouting traps, including the Qwen rows.

**State output constraints explicitly.** For bounded templates, fixed section
order, or hard length limits, spell out every constraint in the brief and
validate the result before using it.

**Allow negative results.** Tell the worker that finding nothing is valid and
require it to report `not found` instead of widening the search or inventing a
weak finding.

### Size the worker pool

When the user specifies the worker pool:

- preserve the exact count and agent family for Claude, Codex, or any other
  agent supported by the installed Orca runtime;
- treat the coordinator as separate from the requested worker count unless the
  user says otherwise;
- if available concurrency is lower than the requested count, create the full
  task graph and dispatch it in waves as slots become available; do not silently
  reduce the pool;
- report an unsupported agent type or hard runtime limit instead of replacing
  it with another model.

When the user does not specify the worker pool:

1. Identify independent work units and dependency edges.
2. Use one worker per useful independent unit, bounded by the runtime's
   available concurrency.
3. Use at least two workers when parallel execution was explicitly requested.
4. For one indivisible question, use multiple independent evaluations rather
   than inventing fake subtopics.
5. Choose the families with the summoning rules above. Do not require a 1:1
   ratio between families.
6. Do not create workers with no distinct assignment or evaluation role.

### Decompose

Use for a task with clearly independent parts. Give each worker exclusive
ownership of a bounded subtask, then have the coordinator integrate the
results.

When fact workers participate in a large task, make decomposition a dependency,
not an informal suggestion: the coordinator or a judgment worker produces the
task boundaries, required evidence, dependency edges, and acceptance criteria
first. Keep each fact-worker prompt self-contained and small. A genuinely indivisible
high-context problem stays with a judgment worker or the coordinator.

Examples: architecture and test audits; unrelated feature investigations;
documentation and code analysis.

### Independent comparison

Use for audits, prioritization, debugging hypotheses, design decisions, or
requests for consensus. Give the same evidence and evaluation rubric to every
independent evaluator without showing any evaluator the others' conclusions.

The current session remains the master and does not publish its own conclusion
until all required independent reports arrive.

### Implement and verify

Use when the user authorizes code changes. Partition writers by non-overlapping
module or file ownership and assign remaining workers to read-only research,
testing, or review roles. A reviewer examines the relevant diff and validation
evidence only after its writer dependencies complete.

Do not let multiple workers concurrently edit the same files in one worktree.
For genuinely independent implementations, use isolated Orca worktrees and
explicit file or module ownership, then let the master select and integrate the
result. Never auto-merge competing implementations.

### Independent implementations for important fixes (user, 2026-11-25)

For any fix that matters (a user-facing regression, safety, an urgent client
complaint), give the **same brief** to a Codex implementer and a Claude
implementer on separate branches/worktrees off the same base. Neither sees the
other's result. Compare them with the same tests or evaluation harness, then pick
one or merge the better parts. Urgency is not a reason to skip this. Diagnosis of
an important problem is likewise done independently (Claude, Codex, and Carbon
when the stakes justify it) before the coordinator synthesizes.

### Conflicting reviews

When two reviewers disagree, do not average. On safety, security, data loss or
crisis-handling findings, follow the stricter reviewer until the finding is
fixed or disproved with evidence; send the fix back to the same stricter
reviewer for re-review. If a fix keeps failing the same review, simplify the
design (remove the risky part) rather than patching it again.

### Cost guard for bulk model runs (user incident, 2026-11-25)

Evaluation harnesses, replays and multi-turn simulations can burn a client's API
credits in an hour. Before any run that makes more than a handful of paid model
calls:

1. Estimate the cost from real per-call usage (cache reads, cache writes, output)
   and the planned call count, and tell the user the number.
2. Never run bulk tests on a client- or environment-owned API key (for example a
   dev deployment's secret). Use a local stack whose model calls go through the
   user's own subscription CLI, or a key the user explicitly assigns to testing.
3. Throttle (2 concurrent by default) and stop immediately on a credit, quota or
   usage-limit error; report it and never route around it with another key or
   provider.
4. Remember that "running locally" does not mean free: a local server still
   calls the provider API unless its client is pointed at the CLI.

## Build worker tasks

Create a separate orchestration task and dispatch for each assignment. Every
task specification must contain:

- role and objective;
- exact scope and inputs;
- whether it is read-only or may write;
- exclusions and ownership boundaries;
- required project skills and repository rules;
- evidence requirements, including file paths and line numbers for code claims;
- acceptance criteria and validation commands;
- a compact output schema;
- instruction to ask or escalate when genuinely blocked;
- the result-delivery protocol from `references/supervision.md`, including its
  strict message-size limits;
- instruction to send `worker_done` exactly once with the active task and
  dispatch identifiers.

Do not allow workers to spawn more workers unless the task explicitly requires
nested decomposition.

For comparison tasks, use the same core prompt and scoring rubric. Do not leak
the other worker's findings before the cross-review phase.

## Dispatch and supervise

### Startup proof follows the installed lifecycle

Use the version-matched guide's `worker-start`, `worker-read` and
Dispatch-addressed `send`. A successful start or accepted message alone does
not prove useful work: require task-specific output or tool activity. Do not
read or steer a managed worker through its terminal, press Enter, or retype
its brief. If input is not consumed, follow the guide's recovery procedure;
do not create a duplicate dispatch or writer.

1. Create or select the exact number of dedicated fresh worker terminals for
   the requested or derived agent pool. **The launch path depends on the
   Orca version** (`orca --version`; `references/model-and-effort.md` §1.1):
   on `1.4.218`+ use `worker-start` for approved claude, codex and antigravity
   workers, and other explicitly approved agents supported by the installed
   guide. OpenCode is limited to the dated Biingle exceptions. Historical
   low-level terminal recipes are not a reason to bypass the current guide.
2. Inspect the start receipt and bounded `worker-read` output. Handle a
   blocking startup prompt through the guide's recovery procedure, not by
   resending a brief through terminal keystrokes.
3. Dispatch all dependency-free tasks as one parallel wave.
4. Verify that every worker actually started the assigned task; a created
   terminal, accepted dispatch, `ready`, `running`, heartbeat, or copied task
   text alone is not proof of useful work.
5. End the turn after starting independent workers, as the installed guide
   directs; Orca wakes the coordinator. Do not run polling/watch scripts or
   consume coordination mail in a background process. At a wake or material
   status request, use bounded `worker-read` and lifecycle state to distinguish
   useful progress, provider refusal and uncertain liveness.
6. Silence alone is not worker failure or permission to retry, close or replace it.
7. Accept completion only through a valid `worker_done` from the worker that
   owns the active dispatch.
8. Handle questions and escalations promptly. Create a decision gate only when
   a user choice would materially change scope, risk, or outcome.
9. Dispatch dependent review or integration tasks only after their prerequisites
   are complete.
10. After every accepted `worker_done`, immediately choose the terminal's next
    owner. Transfer it to an immediate follow-up Dispatch, explicitly retain it
    only when the user asked to keep it live, or release it before acknowledging
    the Delivery or waiting again. A completed Task does not prove its terminal
    was reclaimed.
11. Before the final answer, inspect the Run's worker resource accounting. Every
    Dispatch must be active for a stated reason, transferred, explicitly
    retained by user request, or released. Do not finish with an unexplained
    reclaimable, release-pending, or release-unknown worker.

## Synthesize as master

Inspect the actual worker outputs and relevant artifacts; do not summarize from
terminal status alone.

For decomposed work, integrate the non-overlapping results and resolve interface
gaps. For independent comparison or cross-review, classify findings as:

- **agreement**: independently found by multiple workers, or proposed by one and
  validated with evidence by assigned reviewers;
- **partial agreement**: the problem is accepted but priority or solution
  differs;
- **unique supported finding**: raised by one worker with sufficient evidence;
- **unresolved**: evidence is missing or a user/product decision is required.

Never manufacture consensus by majority vote. Prefer source evidence, runnable
validation, project constraints, and explicit trade-offs.

Return one concise master report containing:

1. topology and worker assignments;
2. final answer or completed changes;
3. agreements and material disagreements;
4. evidence and validation performed;
5. unresolved decisions or follow-up work.

Do not paste full worker transcripts unless the user asks for them.
Do not expose raw report artifacts or long orchestration message bodies merely
because they were delivered to the coordinator.

## Example triggers

- "이 프로젝트 개선점을 Claude와 Codex에게 병렬로 분석시키고 종합해."
- "두 워커가 독립적으로 원인을 찾고 서로 검토하게 해."
- "마스터 하나 두고 서브 워커 둘로 이 작업 진행해."
- "Codex 세 개, Claude 두 개를 띄워서 영역별로 조사하고 마스터가 종합해."
- "작업을 모듈별로 나눠서 병렬 구현하고 마지막에 검증해."

## References

Read the file that matches what you are about to do. Do not skip one because its
rules sound familiar — each holds requirements this file only names.

| Before you | Read |
|---|---|
| choose agent families for a wave, or check whether a provider has room | `references/quota-and-readiness.md` |
| launch any worker (which path works per agent), pick its model or effort, or check which agents exist here | `references/model-and-effort.md` |
| dispatch, and for as long as any worker is live | `references/supervision.md` |
| set up cross-review, or review a pull request | `references/review-topologies.md` |

`references/supervision.md` is not optional for a run that dispatches anything: it
carries the startup-proof, stall-detection, completion-audit, and message-size rules,
and a run that skips it reports workers as working or complete without evidence.
