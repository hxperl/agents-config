---
name: change-risk-map
description: Build a single self-contained HTML "change risk map" for a pull request, branch or commit range — a map of where the change lands plus one card per risky change (branch/condition logic, data or API contract, lifecycle/state/transaction, security surface, outbound effects), each with a before/after truth table, a hover popup showing the real diff hunk, a link pinned to the commit, and the tests that lock it. Use when the user asks to visualize a PR or diff, draw the important changes, make a review map or change map, explain what an agent-written change really does, or attach a visual summary to a PR. Works for frontend, backend, mobile and infrastructure code.
---

# Change Risk Map

Reviewers stop reading agent-written diffs line by line. This skill turns a
change into one HTML page that shows **only what can break behavior**, and
proves every claim on it with the real diff and the real tests.

The output is one HTML file with inline CSS and JS: no CDN, fonts, images or
network calls. Clicking a code reference opens the source at the exact commit.

## What goes on the page

1. **Map** — lanes for the layers the change crosses (for example UI, state,
   API client, server, database, external services). A changed node is yellow;
   the dots on a node show which kinds of cards touch it. Clicking a node
   filters the cards.
2. **Cards** — one per risky change, never one per file. Each card has:
   - a kind, a one-line title that states the behavior change, and a badge;
   - a short "why it matters" paragraph;
   - code references: hover shows the diff hunk, click opens the pinned source;
   - a before/after table where **only the rows whose outcome changed** are red;
   - the tests that lock it and what reverting the change did.
3. **Folded list** — low-risk changes (renames, imports, comments, formatting,
   logs) behind a `<details>`.

## Card kinds

Make a card only when the change belongs to one of these. Everything else goes
to the folded list.

| kind | What it covers | Frontend examples | Backend examples |
|---|---|---|---|
| `branch` | A condition, guard, switch, early return or validation whose outcome changes for some input | eligibility checks, route guards, form validation, feature-flag checks | authorization-free business rules, status transitions, input validation, error codes |
| `data` | A contract between two parties: request/response shape, schema, serialized model, storage key, query parameter name | API client body and response types, persisted storage keys, route/query keys | DTOs, DB migrations, constraints, event payload schemas, config keys |
| `life` | When things are created, reused, cached, locked, retried or torn down | widget/component keys, cache keys and stale time, effect dependencies, subscriptions | transaction boundaries, row locks, retries and idempotency, job scheduling, cache TTL |
| `surface` | Who or what may now do something they could not before | HTML injection, allowlists, token storage, permission prompts, iframe/webview bridges | authorization rules, newly exposed endpoints, rate limits, signature/allowlist changes |
| `effect` | Calls that leave the process and cannot be taken back | analytics events, push or deep-link dispatch, third-party SDK calls | events/messages published, payments, emails, webhooks, external API calls |

Badges: `ok` = locked by a test that fails when reverted; `warn` = works but
has a cost or a dependency outside the repo; `risk` = something unverified that
could hurt users or data. Put the unverified thing in the badge text.

## Rules (these are what make the page trustworthy)

1. **Every card points at a real diff hunk.** Copy snippet lines from the
   actual diff (`git diff`, `gh pr diff`). If you cannot point at a hunk, there
   is no card. Never invent code for a snippet. To shorten a long hunk, replace
   the skipped lines with one `~` line (rendered as "⋯"); never drop lines
   silently, because the popup would show code that does not exist.
   Unchanged code that a card depends on (the consumer that reads a changed
   shape, the caller of a changed guard) may be a snippet too: use only
   context lines (` `/`!`) and say "unchanged" in its title. Code outside the
   repository (dependencies, other services) cannot be pinned to this commit:
   cite it in `why` or `legend` with the package and version or repository and
   commit you read.
2. **Pin to the full commit SHA.** Use `git rev-parse <ref>` for the 40-character
   SHA. A snippet's `line` is the head-file line of its first `!` line, or of
   its first non-removed line when it has no `!`; take it from the file at that
   SHA with `git show <sha>:<path> | grep -n '<text>'`. The build script rejects
   short SHAs, and `check_snips.py` rejects a `line` outside the snippet.
3. **Truth-table rows come from the tests' real inputs.** Read the test file and
   use its input values and case names. Do not add illustrative inputs the
   tests do not use; if a case matters but has no test, keep the row and say
   "no test" in the legend.
4. **Mark only changed outcomes.** A row is red (`1`) only if the result differs
   between before and after. When "before" could not happen (the code path did
   not exist), compare against the simplest version that would have been
   written without this change and say so in the legend.
5. **Revert evidence is measured or marked missing.** Write "reverting X fails N
   tests" only if you or the PR author actually reverted and ran it. Otherwise
   write "not recorded". Never estimate a count.
   - **Run it where the changed path runs.** A web-only branch is exercised only
     by tests run on the web platform (for example `flutter test --platform
     chrome`, a browser test runner); a VM or Node run of the same file passes
     whether the fix is there or not. Do not conclude "this test cannot run on
     that platform" from its imports: try it. Name the platform in the revert
     text.
   - **Say whether CI runs that platform.** Find the test command in the CI
     configuration. A change that only a local Chrome run catches is "locked
     locally, not in CI": badge it `warn`, not `ok`.
   - **Name the test set you ran**: the test files the PR touched, plus any
     other suite CI runs for those paths (a separate root or app test target,
     golden tests). A test that fails in a set you did not run is not evidence
     either way.
6. **Say what you did not check.** Server behavior outside the repo, production
   data, subscribers, other clients: put it in the badge or legend.
7. **Verify the consumer before calling a contract change safe.** For a `data`
   card, open the code that reads the changed shape and quote it in a snippet.
8. **Write in the user's language.** Titles state behavior ("Sellers can now
   refund their own orders"), not code ("Update RefundPolicy").
9. **Privacy.** The page embeds source code. Keep it local unless the user says
   where to share it. Never upload it to an external service on your own.

## Steps

1. Resolve the change: PR number, branch or range. Refresh the remote
   (`git fetch`), record base and head SHAs, and get the diff.
2. List production files and test files separately. Read every production hunk
   and sort it into a card kind or the folded list.
3. For each card, read the code around the hunk and the consumers it affects,
   then read the tests that exercise it. Build the table from the test inputs.
4. Record revert evidence: run the mutation if it is cheap and you are allowed
   to run tests; otherwise use what the PR records, or "not recorded".
5. Write the data JSON (schema below). Start from
   `assets/example-frontend.json` or `assets/example-backend.json`.
6. Check the snippets against the code:
   `python3 -I <skill>/scripts/check_snips.py data.json <repo> <base sha> <head sha>`.
   Exit 0 means every snippet is real code at those commits. Fix every
   mismatch it reports; do not build until it passes.
7. Build: `python3 -I <skill>/scripts/build.py data.json out.html`. It refuses to
   build if a card has no snippet, a node is missing, a table row is malformed
   or the SHA is short. Fix the data, not the script.
8. Verify: find a `playwright-core` install (any project's `node_modules`, or
   `npm ls -g playwright-core`); if its browser is missing, install the matching
   one in that directory with `npx playwright-core install chromium`. Run
   `node <skill>/scripts/verify.js <dir containing node_modules> out.html <outdir>`.
   It renders headlessly, so it never takes over the user's screen. It checks
   that every card renders, the hover popup opens, and the page has no errors.
   Then **open `full.png` and `hover.png` and look at them** before saying the
   page is done. If no playwright-core exists, say the render was not verified.
9. Report the HTML path and anything marked unverified.

## Data schema

```jsonc
{
  "meta": {
    "title": "#123 What changed — change risk map",
    "subtitle": "head <code>…</code> · base <code>main</code> · prod files 4 (+88 −39) · tests 3 (+210)", // HTML
    "repoUrl": "https://github.com/org/repo",   // no trailing slash
    "sha": "<40-char head SHA>"
  },
  "lanes": [ { "title": "API", "nodes": [ { "id": "ctrl", "name": "POST /orders/{id}/refunds", "file": "src/…", "changed": true } ] } ],
  "flow": "one line describing how a request travels across the lanes",
  "snips": {
    "key": { "path": "src/…", "line": 41, "title": "file.ts:41 — what this hunk is",
             "body": "+added\n-removed\n!key line (highlighted)\n context\n~ 12 lines skipped" }
  },
  "cards": [ {
    "kind": "branch|data|life|surface|effect",
    "nodes": ["ctrl"],                         // map nodes this card touches
    "title": "behavior change in one line",
    "badge": ["ok|warn|risk", "short label"],
    "why": "HTML paragraph",
    "refs": ["key"],                           // snippet keys, at least one
    "table": { "head": ["input", "before", "after"],
               "rows": [ ["cell", "cell", "cell", 1] ] },   // trailing 0/1 = outcome changed
    "legend": "HTML, optional",
    "evidence": { "tests": ["exact test names"], "revert": "what reverting showed, or 'not recorded'" }
  } ],
  "minor": [ { "ref": "optional snippet key", "text": "HTML" } ],
  "footer": "HTML: how the page was made and what it did not check"
}
```

Text fields marked HTML (`subtitle`, `why`, table cells, `legend`, `minor.text`,
`footer`) are inserted as HTML: escape `<` as `&lt;` when you mean code. Every
other field, including `title`, `badge` text, `evidence.tests` and
`evidence.revert`, is plain text and shown literally, so `<code>` there appears
as characters. Snippet bodies are escaped by the page. The last column of a table is
the "after" column and is styled as such.

## Files

- `assets/template.html` — the page; the build script injects the data.
- `assets/example-frontend.json`, `assets/example-backend.json` — complete
  examples at the expected quality. Build either to see the target output.
- `scripts/check_snips.py` — checks every snippet against the code at the base
  and head commits.
- `scripts/build.py` — validates the data and writes the HTML.
- `scripts/verify.js` — headless render check with screenshots.
