# Cross-review and pull-request review

Loaded when the request asks agents to critique each other, reach consensus, or review a pull request. PR review has a mandatory prerequisite skill — read this before creating any PR-review task.

### Cross-review

Add one tracked cross-review round when the user asks agents to discuss,
critique, agree, or reach consensus, or when a high-impact decision materially
benefits from adversarial review.

After all initial tasks complete, build a bounded review graph:

- With two workers, use reciprocal review.
- With three to six workers, use a ring or balanced assignment so every report
  receives at least one independent review. Prefer cross-family review when
  multiple agent families are present.
- With more than six workers, group related outputs and assign designated
  reviewers per group. Do not create an all-to-all `N²` review graph unless the
  user explicitly requests it.
- Give each reviewer only the completed reports needed for its assignment.
- Ask reviewers to identify supported agreements, weak claims, missing
  evidence, and priority changes.
- End after one review round unless a concrete unresolved question justifies
  another.

Do not use open-ended agent conversation. It obscures ownership and can loop.

### Pull-request review

Treat the user's current worktree and index as immutable. Before dispatch,
record `git status --porcelain=v1`. Every worker prompt must prohibit
`git checkout`, `git switch`, `git reset`, `git restore`, and `git stash` in
that worktree. Exact base/head inspection and tests must use a unique isolated
Orca worktree or a `/tmp` tree made with `git archive`. Audit the baseline after
each completion; stop and discard any worker result that changed it, restore
only worker-created changes, and rerun that review in isolation.

Before creating any PR-review task, read and follow the user-level
`review-pr-with-intent` skill completely. Resolve its absolute `SKILL.md` path
and include that path as a mandatory prerequisite in every Claude, Codex, or
other worker task; never assume a fresh worker will discover the skill
implicitly.

Grade every PR first (SKILL.md, "Size the review to the change") and state the
grade. Simple: one Claude worker and one Qwen reviewer independently review the
verified base-to-head diff. Normal: Claude and Codex (`gpt-6.2-sol`), with Qwen
as rule checker. High-stakes: Claude, Codex and Gemini 4 Carbon High, with Qwen
as rule checker; follow the stricter verdict on safety, security and data
findings (SKILL.md, Conflicting reviews). Add a Qwen or Hydrogen Low worker when
the PR needs bulk evidence (call-site counts, citation sweeps); its output is
evidence, not findings. If Codex is unavailable, use Claude plus the
coordinator's independent review (plus Carbon High on High-stakes PRs when
quota permits) and report the reduced topology; Qwen does not fill a Normal or
High-stakes reviewer slot. OpenCode is globally
prohibited, not an alternate reviewer. Each task must also
embed the intent-aware core contract: read the entire live PR body, commits,
comments/reviews, linked tickets and predecessor/successor/stacked PRs; produce
the complete intent ledger before findings; do not classify verified follow-up
scope as a current blocker; turn unclear intent or merge order into an author
question.

Reject reports that omit the intent ledger or fail to verify declared deferrals.
In the default topology, run one tracked consensus round after both valid
reports arrive: each reviewer critiques the other's report and fact-checks its
cited evidence and intent ledger. The coordinator independently adjudicates
every material disagreement and may publish only the verified in-scope finding
set. If the reviewers still disagree on a material point, add Gemini 4 Carbon
High as tiebreaker after checking shared Gemini headroom. If one reviewer family is unavailable, the coordinator completes a
full independent review in its place; report this degraded topology.
Preserve the per-PR pool and consensus round separately in a multi-PR request.
