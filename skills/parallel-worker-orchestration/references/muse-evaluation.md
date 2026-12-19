# Muse evaluation in the authorized personal Biingle scope

Read SKILL.md's dated exceptions first. This reference does not authorize
OpenCode on other projects, Qwen through OpenCode, paid fallback, or replacing
required Claude/Codex/Carbon reviewers or Biingle's production model.

## Model and serving evidence (2026-12-19)

- User gateway notice: `muse-optimal` now selects Muse Glimmer 1.5 30B;
  `muse`, `muse-glimmer`, `muse-glimmer-1.5` are aliases. The old `inkling`,
  `inkling-optimal` and `inkling-2-mini` aliases are retired.
- Authenticated gateway model discovery confirmed `muse-optimal` and
  `qwen-optimal` with `max_model_len=524288`. This is advertised capacity,
  not a successful full-context test. Qwen is unchanged by the notice.
- Text and image input are enabled and video input disabled per the notice.
  A model's upstream video capability does not enable the gateway's video route.
- The [model page](https://dev.meta.ai/models/muse-glimmer) publishes xhigh
  benchmark results. They are upstream results, not local Biingle measurements.

## Effort controls

The [official prompting guide](https://dev.meta.ai/docs/muse-glimmer/prompting)
documents `reasoning_effort` values `low`, `medium`, `high`, `xhigh` and strength
values 8, 32, 256, 512 respectively. It rejects other levels such as `none` or
`max`. A system `Reasoning strength: <number>` line overrides the request;
check for that override when comparing effort levels. Do not copy levels from
another model's menu. Omitted-effort defaults can differ between serving paths.

Keep these claims separate:

1. Official model documentation supports the level.
2. OpenCode configuration exposes a selectable variant and sends the request.
3. The gateway accepts the request.
4. Serving configuration/telemetry proves that the template applied the level.

HTTP 200 and different response lengths prove neither item 4 nor a particular
amount of computation. Record requested effort and effective effort separately;
mark the latter unverified if the gateway does not report it. Start bounded
copy/extraction work at low; consider higher effort for complex reasoning only
after measuring the latency and result on the same task. Do not make xhigh the
global default based on a published benchmark.

## OpenCode version matters

On locally observed v2.4.5, configuration uses `providers`,
`package: @opencode/ai/providers/openai-compatible`, `settings.baseURL`, and
`models`. Effort variants are an array of `{id, body: {reasoning_effort}}`.
Use a credential reference outside Git; never put a key in examples, briefs or
reports. Preserve the current default model. Check the installed CLI's schema
and resolved catalog; older v1 `provider`/`npm` examples are incompatible.
See [provider configuration](https://opencode.ai/docs/providers/).

## Comparison protocol

- Freeze the same synthetic tasks, expected answers, tool schemas and rubric
  before calls. Use native tool calls for tool-selection tests; never invoke
  real reminder or health tools as a benchmark side effect.
- Include calculation, rule/transaction reasoning, personalized copy and tool
  selection. Report failures to connect separately from wrong answers. Review
  naturalness independently; keyword checks are not a language-quality score.
- Use one concurrent remote call on a busy machine, an explicit call/token/time
  cap, no automatic retries and no paid fallback. Stop a route on authentication,
  billing or quota refusal. Select free candidates from a current zero-price
  catalog; do not infer free pricing from a provider name or subscription.
- Separate first generated delta from first user-visible answer/tool delta.
  State whether completion tokens include reasoning. Different tokenizers and
  output lengths limit token/s comparisons; do not relabel that as visible
  answer token/s or model-only decode speed.
- Save final answers, tool arguments, usage, timing and method. Discard reasoning
  traces and secrets. Label one-sample small-suite results exploratory. They do
  not establish broad accuracy, effective xhigh, long-context/image quality,
  or justify production/judge promotion. Re-evaluate a repointed alias.
