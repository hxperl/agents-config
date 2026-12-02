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

For every PR, assign one Claude worker by default to review the verified
base-to-head diff; the coordinator's own independent review is the second view.
Codex (`gpt-6.1-sol`) and Claude serve as judgment and review voices. Add
Gemini 4 Carbon High for pre-prod or design-critical PRs when availability and
shared Gemini headroom allow it.
Use permitted Qwen workers for bulk evidence such as call-site counts. Add a
bounded Hydrogen Low check when it contributes independent evidence. Embed
the intent-aware core contract in each task: read the entire live PR body, commits,
comments/reviews, linked tickets and predecessor/successor/stacked PRs; produce
the complete intent ledger before findings; do not classify verified follow-up
scope as a current blocker; turn unclear intent or merge order into an author
question.

Reject reports that omit the intent ledger or fail to verify declared deferrals.
In the default topology, run one tracked consensus round after every valid
report arrives (the Claude worker's, the coordinator's own, and Carbon's when
added): each reviewer critiques the others' reports and fact-checks their
cited evidence and intent ledgers. The coordinator independently adjudicates
every material disagreement and may publish only the verified in-scope finding
set. If the reviewers still disagree on a material point, add Carbon High when
its model ID and shared Gemini headroom are available. If one reviewer family
is unavailable, the coordinator completes a full independent review and
reports the reduced reviewer pool.
Preserve the per-PR pool and consensus round separately in a multi-PR request.
