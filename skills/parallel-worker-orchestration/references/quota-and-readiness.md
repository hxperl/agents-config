# Quota balancing and provider readiness

Loaded by `parallel-worker-orchestration` before a flexible dispatch wave. The routing decision itself lives in SKILL.md; this file holds the arithmetic, the thresholds, and the Qwen Code readiness check.

> Gemini 3.8 Flash on Antigravity **is** metered: read its `Gemini Models`
> buckets in `rateLimits.antigravity` like any other provider. The separate
> `Gemini 4 Argon` bucket is weekly-only; one research task used 14% of it
> (2026-10-19). Treat Argon as constrained by default.
>
> **2026-11-20:** Qwen Code is back and shares fact collection with Flash
> (SKILL.md, "Summoning rules"). It has no usage quota. When the Antigravity
> `Gemini Models` bucket is exhausted, all fact work moves to Qwen rather than
> onto Claude.

### Balance provider quotas before flexible dispatch

Before choosing agent families for a new wave, run `orca account list --json`
and inspect `result.rateLimits`. Use the live provider `status`, short-window
usage (`session`), long-window usage (`weekly` or `monthly`), reset time, and
reset credits when present. Recheck before a later wave if the run is long or a
provider has crossed a threshold; do not poll usage while workers are already
running.

**Qwen Code needs no quota check.** It runs through the company gateway, has
no usage quota (user, 2026-11-20), and has no entry in `result.rateLimits`. Do
not treat that absence as `unknown` and do not apply the constrained/critical
thresholds to it — those describe metered provider quotas.

**Check instead that the gateway answers**, once per wave that has a Qwen slot,
with a one-line non-interactive query from a scratch directory:

```bash
qwen "Reply with exactly: OK"   # expect OK and exit 0
```

Measured 2026-11-20 on `qwen` 0.28.0: `OK`, exit 0, about 8 s. `-p/--prompt`
still works but `qwen --help` marks it deprecated in favour of the positional
prompt. A non-`OK` answer or a non-zero exit means Qwen is unavailable for the
wave: report it and give its share of the fact work to Flash.

Never `cat` or print `~/.qwen/settings.json`. Its `env` holds token values in
plaintext. When you must confirm a setting, select that one key with `jq`
(for example `jq '.tools.approvalMode' ~/.qwen/settings.json`) and never print
`env` or the whole file. Do not probe the gateway URL by hand either: a
guessed URL that returns `000` reads as "Qwen is down".

Qwen's lack of quota does not change what it may do. It takes narrow,
checkable fact work only (SKILL.md), so headroom never moves implementation,
review or judgment onto it.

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
4b. Mechanical work is divided between Gemini 3.8 Flash and Qwen Code (all of it to Qwen when the Gemini bucket is out) regardless of how healthy the metered
   providers look. Headroom decides how to split work that needs judgment; it
   does not promote fact-collection back onto a metered provider.
5. Never reduce required verification, silently change model family, or claim
   a quota value that was not returned by Orca. If all suitable providers are
   critical, queue the remaining wave and tell the user the reset timing.

Record the quota snapshot used for the decision in coordinator notes, but keep
user updates concise and do not expose account identifiers or credentials.
