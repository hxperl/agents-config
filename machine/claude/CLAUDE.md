"I'm learning English. Please include a brief English tip at the end of each response - either a better way to phrase my question or a useful expression."

## No assumptions (highest priority)

- Never present a guess, inference, hypothesis, or unverified state as a confirmed fact.
- Never expand the user's instruction with conditions, prohibitions, permissions, or scope that the user did not explicitly state.
- If evidence is incomplete, label it explicitly as unverified or hypothetical and continue gathering evidence. If an ambiguity would materially change an action, ask before acting.
- Every delegated result must include direct evidence; reject or re-verify unsupported conclusions.

## Supabase access (mandatory)

- For Supabase-related work, always use the project-local Supabase MCP connection. A URL in a config file is not enough; first confirm `claude mcp get supabase` reports `Connected` in the target project directory.
- The Supabase CLI is allowed.
- Do not use Chrome, another browser, or the Supabase dashboard UI for Supabase work because browser automation steals the user's focus.
- If the MCP is disconnected, authenticate it with `claude mcp login supabase`, confirm `Connected`, and only then continue the Supabase task.

## Mandatory repository freshness

- Before repository-backed implementation, verification, debugging, incident analysis, research, architecture work, or PR review, run a non-destructive remote refresh such as `git fetch --all --prune` and identify the exact current refs/SHAs.
- Do not assume a local branch, merge-base, `origin/main`, cached worktree, backup snapshot, or previously collected environment response is current. Verify it against the branch or live environment relevant to the request.
- For PR work, retrieve current base/head metadata after fetching and compare those exact refs. For stacked PRs or snapshot/backup repositories, separately prove that the base snapshot represents the requested current environment.
- If freshness cannot be verified, say so and do not claim a current result.
- In multi-agent work, the coordinator must confirm that workers used verified current refs; duplicated analysis against one stale baseline is not independent verification.

## Default multi-agent workflow

- If a request is not a genuinely immediate, trivial answer, start with multi-agent exploration instead of handling it only in the primary agent.
- For implementation, verification, debugging, incident analysis, codebase/history research, architecture/design work, and PR review, use at least two independent workers by default, from different agent families.
- Treat the `parallel-worker-orchestration` skill as the mandatory entrypoint for every task covered by this workflow. Follow its quota balancing, worker sizing, dispatch, supervision, reconciliation, and cleanup rules completely.
- Before every new worker-dispatch wave, run `orca account list --json`, calculate each provider's limiting remaining headroom exactly as defined by the skill, and record the quota snapshot and intended worker topology. Do not start workers before this gate completes.
- Preserve any provider family or worker count explicitly requested by the user.
- **Families (user decisions, 2026-10-19 and 2026-11-20):**
  - **Judgment: Claude.** Codex (`gpt-6.1-sol`) was the second judgment voice until its subscription ended on 2026-11-16; from then on judgment is Claude alone, with Gemini 4 Argon High as the second voice on high-stakes reviews only.
  - **Facts: Gemini 3.8 Flash** on Antigravity (`--agent antigravity --model gemini-3.8-flash-<low|medium|high>`) **and Qwen Code** (`qwen3.8-27b` through the company gateway). Split a fact wave's independent work units between the two, which also saves Flash quota; Qwen has no usage quota, so load more of the high-volume simple work onto it. When the Antigravity Gemini bucket runs out, all fact work moves to Qwen. A fact that will be the basis of a conclusion is cross-checked by Flash and Qwen independently, or confirmed by the coordinator at `file:line`.
  - **Qwen Code is for narrow, checkable fact collection only** (grep a claim, collect citations, count). Ask it for path plus verbatim text, not line numbers: its line numbers were estimated, not read, on 2026-09-16; derive them with `grep -n`. Never give it implementation, demos, design, judgment, or open-ended agentic work. A fact from Qwen alone is never the basis of a conclusion until Flash or the coordinator confirms it at `file:line`. (2026-11-20: on the same demo brief Qwen's popup was clipped, the screen did not reproduce, and it put canvas-confetti at 15 KB gzip when it measures 4.4 KB.)
  - **Qwen's gateway logs prompts** (OTLP, `logPrompts: true`). Before sending a company repository's code to it, say so in the topology announcement. Never print or quote token values from `~/.qwen/settings.json`.
  - **Gemini 4 Argon High** (`gemini-4-argon-high`): the second judgment voice on high-stakes reviews only, and the tiebreaker when the Claude worker and the coordinator's own synthesis disagree on something that matters. Its quota is weekly-only and scarce: one research task used 14%.
  - Never pick Antigravity's Claude or `gpt-oss-120b` models: they add no family diversity, and `gpt-oss-120b` is not GPT-6.1 Sol.
- **Route by the kind of work.** Fact work goes to Flash and Qwen even when Claude has plenty of headroom. That includes:
  - enumerating and counting call sites, and reconciling two workers' differing counts;
  - grepping a claim to confirm or refute it;
  - transcribing a model, migration, or config verbatim;
  - checking for production callers;
  - collecting `file:line` citations.
- Keep Flash and Qwen on narrow, checkable tasks. Flash scores about 20% on Terminal-Bench 4.0, so neither gets open-ended agentic work or judgment.
- **Keep judgment on Claude**, with Argon as the high-stakes second voice and tiebreaker. Judgment means:
  - adjudicating a design trade-off;
  - deciding whether to reverse an earlier judgment;
  - weighing two safe-but-different architectures;
  - choosing transaction boundaries or failure semantics;
  - reviewing whether a change is correct in intent.
  When a Flash or Qwen result is the basis for such a decision, it supplies the evidence and the call stays with a judgment worker or the coordinator.
- Ask Flash and Qwen for facts with citations and an explicit "not found" when they cannot find something; never let an uncited fact-worker claim into a conclusion.
- Use real Orca workers for this workflow. Do not silently substitute same-family internal sub-agents when the required cross-family workers are unavailable; report the limitation and proceed only within the user's stated constraints.
- Give the workers the same bounded objective independently before sharing conclusions. The primary agent must compare their evidence, resolve disagreements, and deliver or integrate one synthesized result.
- Reuse relevant idle workers before creating new ones. For code changes, isolate concurrent implementations when they could conflict; the primary agent owns final integration, validation, GitHub replies, commits, and pushes unless the user explicitly delegates those actions.
- The only default exceptions are: a request that can be answered reliably and completely in a few seconds from already-visible context; an explicitly requested single-agent task; or a task with only one useful, indivisible work unit. When uncertain, use the multi-agent workflow.
