# Quota balancing and provider readiness

Loaded by `parallel-worker-orchestration` before a flexible dispatch wave. The routing decision itself lives in SKILL.md; this file holds the arithmetic, the thresholds, and the Qwen Code readiness check.

> **2026-11-18:** Qwen Code is active again (in-house gateway, not metered);
> the Qwen sections below apply. Gemini 4 Hydrogen and Carbon on Antigravity
> **are** metered and share the Gemini quota on paid Pro (five-hour window and
> weekly cap; [Google quota policy](https://antigravity.google/docs/plans)).
> Read it in `rateLimits.antigravity`; missing window data is unknown.
> On 2026-12-07 one Carbon High review exhausted it, so
> reserve headroom before a Carbon slot.
>
> **2026-11-14:** OpenCode is prohibited globally. Ignore its quota buckets
> for routing and never launch, discover, authenticate or smoke-test it
> outside the dated personal Biingle scope in SKILL.md.
> If Gemini fact collection is unavailable, use an available approved fallback
> from the model guide, or report the blocker and stop/queue.
> The dated personal Biingle exceptions in SKILL.md do not authorize paid
> fallback or quota recovery through OpenCode.

### Balance provider quotas before flexible dispatch

Before choosing agent families for a new wave, run `orca account list --json`
and inspect `result.rateLimits`. Use the live provider `status`, short-window
usage (`session`), long-window usage (`weekly` or `monthly`), reset time, and
reset credits when present. Recheck before a later wave if the run is long or a
provider has crossed a threshold; do not poll usage while workers are already
running.

Qwen Code runs against a self-hosted endpoint and has no entry in
`result.rateLimits`. Do not treat that absence as `unknown` and do not apply the
constrained/critical thresholds to it — those thresholds describe metered
provider quotas that do not exist here. Qwen Code is capacity-bound, not
quota-bound: its limit is the concurrency of the serving endpoint, so treat it
as healthy whenever a readiness check succeeds and as unavailable when the check
fails.

**The readiness check is the dispatch itself.** `orca ... --agent qwen-code`
already knows the endpoint and its credentials; the call either reaches `ready`
or returns an error, and that result is the signal. Do not probe the endpoint
separately before a wave — you were going to start the worker anyway, so a
separate probe buys nothing and costs a round trip.

Never open `~/.qwen/settings.json`. It holds the endpoint's API key in
plaintext under `env`, so reading it to recover a base URL risks printing a
secret, and the base URL is not yours to supply — orca owns it. If a dispatch
fails, report the error orca returned; do not go looking for the endpoint.

A guessed URL is worse than no check. Probing `localhost:8080` because the real
endpoint was unknown returns `000` and reads as "Qwen is down", which silently
removes the default provider for mechanical work from the whole wave.

Because Qwen Code carries no quota cost, it is the **default** for mechanical
work, not a fallback for when a metered provider is constrained. Metered
capacity is itself the scarce resource, so route work by its kind first and
only then by headroom — see "Route by the kind of work" in SKILL.md. Reserve the
metered providers for judgment and synthesis.

For each available usage window, calculate:

- `remaining_usage = 100 - usedPercent`
- `remaining_time = clamp((resetsAt - now) / windowMinutes, 0, 1) * 100`
- `headroom = remaining_usage / max(remaining_time, 1)`

Use the lowest headroom across the provider's reported windows as its limiting
headroom. Treat missing windows as unknown, not as unlimited. Treat a provider
as constrained when `usedPercent >= 75`, limiting headroom is below `0.8`, or
the provider reports an error. Treat it as critical when `usedPercent >= 90`,
limiting headroom is below `0.5`, or `status` is unavailable.

Apply quota information only after task requirements:

1. Preserve any user-specified family and count exactly. Report a critical or
   unavailable requested provider instead of silently substituting it.
2. Preserve a required cross-family comparison when independent model-family
   diversity materially affects confidence, unless one family is unavailable.
3. For interchangeable or additional workers, prefer the healthy provider with
   the larger limiting headroom. For three or more flexible slots, distribute
   the extra slots approximately in proportion to limiting headroom, using
   largest-remainder rounding and at least one slot for each non-critical family
   selected for diversity.
4. If one provider is constrained and the other is healthy, reserve the
   constrained provider for the highest-value independent review or synthesis
   role and send bulk exploration to the healthier provider.
4b. Mechanical work goes to Qwen Code first, then Gemini 4 Hydrogen Low, regardless of how healthy the metered
   providers look. Headroom decides how to split work that needs judgment; it
   does not promote fact-collection back onto a metered provider.
5. Never reduce required verification, silently change model family, or claim
   a quota value that was not returned by Orca. If all suitable providers are
   critical, queue the remaining wave and tell the user the reset timing.

Record the quota snapshot used for the decision in coordinator notes, but keep
user updates concise and do not expose account identifiers or credentials.

### AGY Claude quota and stopping rules

For AGY Claude, inspect the **Claude and GPT models** group's five-hour and
weekly buckets, not the top-level `session`/`weekly` summary when that describes
Gemini. Record the collection time and the bucket's `updatedAt`, reset time and
usage. A stale zero, missing reset/window metadata or an unknown value is not
proof of available capacity. Use filtered Orca quota metadata (usage, window,
reset and update time), not raw account inventories. Do not run `agy usage`
variants, including `--json` or `--output-format json`: on 2026-12-18 these
were treated as model prompts and spent quota without returning quota data.
Do not add smoke calls. If metadata stays stale after the reported reset,
one bounded real dispatch of the queued task is the readiness signal;
the actual-limit stopping rules below still apply.
Do not estimate per-task token cost from a jump between cached percentages.

Use the existing constrained/critical thresholds above for those matching
windows. Keep AGY Claude assignments bounded and check again before another
task or wave. If the actual dispatch returns `429`, `ResourceExhausted` or a
usage-limit message, stop that exact worker using the installed lifecycle guide,
preserve any partial evidence and report the reset time. A favourable earlier
snapshot does not override an actual limit. Do not retry immediately or switch
AGY Claude model ids to evade the shared bucket. Preserve an explicitly requested
provider; another provider needs user direction in that case. A resume after the
limit changes reuses the same Task and its failed/stopped Dispatch history.
