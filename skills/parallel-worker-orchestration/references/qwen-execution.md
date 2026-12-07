# Running Qwen Code workers

Loaded when a wave includes a Qwen Code worker: how to launch one through
Orca, how to know it has finished, and how to write a brief small enough for
it.

Qwen Code came back on 2026-11-20 after its workstation upgrade (user
decision). It shares fact collection with Gemini 4 Hydrogen Low (SKILL.md,
"Summoning rules") and takes **narrow, checkable fact work only**: confirm a
claim with grep, collect citations, count. Never give it implementation,
demos, design, judgment, or open-ended agentic work, and never make it a
writer. A fact from Qwen alone is never the basis of a conclusion until Hydrogen
or the coordinator has confirmed it at `file:line`.

Measured 2026-11-20 (user): on the same demo brief, Qwen's popup was clipped,
the screen did not reproduce, and it put canvas-confetti at 15 KB gzip when it
measures 4.4 KB.

### Current Qwen configuration

- The company gateway uses `qwen-optimal` at
  `https://agentapp.enaible.biz/llm/v1`. The gateway can change the underlying
  model behind this alias. On 2026-12-07 Qwen Code 0.29.5 used the alias as
  its default and returned a successful response from Qwen4-35B-A3B.
  The 2026-11-20 Orca launch measurements below describe the earlier setup.
- No usage quota (user, 2026-11-20) and no entry in `orca account list`
  `rateLimits`. The readiness check is a one-line query
  (`quota-and-readiness.md`).
- **The gateway logs prompts.** `telemetry.logPrompts` is `true` and an OTLP
  endpoint is configured, so everything Qwen is sent — the brief and every
  file it reads — reaches the gateway's log. Use Qwen on a company repository
  only when the project's agent data policy allows it, and say in the
  topology announcement that the gateway logs prompts.
- Never `cat` or print `~/.qwen/settings.json`: its `env` holds token values
  in plaintext. To confirm one setting, select that key with `jq` (for
  example `jq '.tools.approvalMode' ~/.qwen/settings.json`) and never print
  `env` or the whole file.

### Launch Qwen Code workers

Use `worker-start` with the agent id **`qwen-code`**:

```bash
orca orchestration worker-start --agent qwen-code --spec-file <brief.md> --worktree current --json
```

Measured 2026-11-20 on Orca 1.4.262 (coordinator, dispatch
`ctx_2b7ce8965ee3`): it started, and Orca launched `qwen --approval-mode yolo`.
The id is `qwen-code`, not `qwen` — `--agent qwen` returns
`agent_unconfigured`. `worker-start --help` does not list `qwen-code` among
its example ids, so do not read that list as the set of usable agents. Do not
pass `--model` or `--effort`; the gateway owns the model.

**Then submit the brief once by hand.** In that run the Qwen TUI came up but
the brief was not submitted as input, and the worker sat idle. Wait for the
Qwen input prompt on its screen, then push it once:

```bash
orca terminal send --terminal <handle> --text "Read <brief.md> and carry it out." --enter
```

Read the worker's screen (`orca terminal read`) to prove it started working.
Send this once; do not resend the brief.

#### Fallback when `worker-start --agent qwen-code` fails

Use the low-level path only then. It worked on 2026-11-20 before the
`qwen-code` id was found. Each command was checked against `--help` on Orca
1.4.262; re-check with `orca <command> --help` after an Orca update.

```bash
# 1. Terminal. Wait until its screen shows the Qwen input prompt.
orca terminal create --worktree <selector> --title "<role>" --command "qwen --yolo" --json

# 2. Task, from a brief file. The brief names the result file path.
orca orchestration task-create --spec-file <brief.md> --task-title "<title>" --json

# 3. Dispatch to that terminal.
orca orchestration dispatch --task <taskId> --to <handle> --inject --json

# 4. --inject alone did not submit the input. Submit it explicitly:
orca terminal send --terminal <handle> --text "Read <brief.md> and carry it out." --enter
```

Then read the terminal (`orca terminal read`) to prove it started working.
`orca terminal send` does not submit without `--enter`: the prompt sits in the
input box and the worker looks idle while having received nothing.

YOLO removes approval prompts. It does not expand the task's authorization,
repository scope, destructive-action rules, or external-write permissions.
Qwen is read-only by role, so every brief says so.

### Completion: Qwen sends `worker_done` when the brief spells it out

Measured 2026-11-20 (coordinator, dispatch `ctx_2b7ce8965ee3`): a Qwen
started with `worker-start --agent qwen-code`, after its brief was pushed with
`terminal send --enter`, ran the completion command itself and delivered
`worker_done` with outcome `succeeded`. So:

1. Put the exact completion command in the brief, with this Dispatch's task
   and dispatch ids filled in:

   ```bash
   orca orchestration send --from <worker handle> --type worker_done \
     --subject "<short status>" --body "<what it did, found, left>" \
     --task-id <taskId> --dispatch-id <dispatchId> --outcome succeeded
   ```

   There is no `orca orchestration worker-done` command on Orca 1.4.262
   (`Unknown command`); the message type `worker_done` goes through
   `orchestration send`. Tell it to use `--outcome failed` when it could not
   finish.
2. Accept completion through that `worker_done`, then inspect its answer as
   for any worker and release the terminal by the ordinary rules in SKILL.md.
   A Qwen fact is still not the basis of a conclusion until Hydrogen or the
   coordinator has confirmed it at `file:line`.

#### Fallback: the result file

Use it on the low-level fallback path, where Qwen did not send `worker_done`
(2026-11-20; Orca reported `Worker stopped without reporting` when its turn
ended), or when a Qwen worker stops without reporting:

1. Name an absolute result-file path in the brief, outside the repository
   being read, and require the whole answer there.
2. Treat the task as finished only when that file exists and the coordinator
   has read it. The escalation is the signal to go and look, not proof of
   completion; a missing or empty file means the task failed.
3. Then fence and settle, in this order (`supervision.md`: stop before
   settling): `orca orchestration worker-stop --dispatch <id>`, then
   `orca orchestration task-update --id <taskId> --status completed --result
   "<result file path>"` (or `--status failed`). On the fallback path
   `worker-stop` fences the Dispatch made by `orchestration dispatch` but does
   not close its terminal, so close it with
   `orca terminal close --terminal <handle>` and confirm it is gone.

### Liveness and recovery

**Read liveness from the terminal's last line.** A stale spinner in scrollback
does not prove the process is live. A live worker shows the Qwen prompt bar;
an exited worker shows a shell prompt and may print
`To continue this session, run qwen --resume <session-id>`.

**Recover a crashed Qwen session when its context is still useful.** Send the
exact printed `qwen --resume <session-id>` command with `--enter`, wait for
the prompt, then send one short instruction describing the remaining work.

### Thinking stays off

Keep `generationConfig.extra_body.chat_template_kwargs.enable_thinking: false`
for narrow Qwen fact work. The checkpoint measurements below are historical.
When the gateway switches models, check the live response before assuming the
same reasoning behavior.

Measured 2026-09-16, one prompt with a known-correct answer, three runs per
arm:

| `extra_body` | completion tokens | reasoning block | accuracy |
|---|---|---|---|
| `{"enable_thinking": true}` (top level) | 320–322 | 1284–1290 chars | 8/8 |
| omitted entirely | 320 | 1284 chars | 8/8 |
| `chat_template_kwargs.enable_thinking: false` | **30** | **0** | 8/8 |
| `chat_template_kwargs.reasoning_effort: "low"` | 349 | 1265–1280 chars | 8/8 |

- A top-level `enable_thinking` is a no-op. Check the key path, not just the
  key.
- `reasoning_effort: "low"` is not "off". Only `enable_thinking: false`
  removes the reasoning block.
- Thinking bought no accuracy on mechanical transcription while costing about
  10x the completion tokens. With thinking on, three workers produced nothing
  in 73 minutes, each killed by the 15-minute stream cap
  (`QWEN_STREAM_MAX_LIFETIME_MS`, default `900000`).

### Never ask Qwen Code for line numbers

Ask for the **path and verbatim text**, and derive line numbers in the
coordinator with `grep -n`.

Measured 2026-09-16: the content was right — 12 of 12 CHECK constraints, 5 of
5 indexes, nothing fabricated — and **all 17 `file:line` citations were
wrong**, off by +17, +17, +10 and +8. A non-constant offset means they were
estimated rather than read. Verbatim text does not have this failure mode:
`grep` confirms or refutes it in one command. On 2026-09-17, with no line
numbers asked for, the same kind of task had 0 fabricated citations.

### Write a bounded Qwen Code brief

- One question, one repository or subsystem, a bounded file set. The
  coordinator does the selection and decomposition.
- Use commands and acceptance criteria rather than long explanations.
- Say it is read-only, name the absolute working directory, and prohibit
  writes anywhere except its result file, if it has one.
- Ask for path plus verbatim text, an explicit `not found` when something is
  absent, and no opinions or recommendations.
- Give the exact `worker_done` command with its task and dispatch ids
  (above). On the fallback path, name the result file and its format instead.
- Enforce a wall-clock budget. At the deadline, send one short stop
  instruction with `orca terminal send --enter` asking it to report what it
  has; do not resend the brief.
- Scope words must be exact. On 2026-09-17 Qwen's one miss was a reasonable
  but narrower reading of "UPDATE".
- For a fact that will support a conclusion, give Hydrogen the same question
  independently and compare (SKILL.md).
