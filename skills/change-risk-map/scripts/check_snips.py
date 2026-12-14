#!/usr/bin/env python3
"""Check that every snippet in a change-risk-map data file is real code.

Usage: python3 -I check_snips.py <data.json> <repo dir> <base sha> <head sha>

For each snippet:
  - the non-removed lines (' ', '!', '+') must appear in the head file as
    contiguous blocks, in order. A '~' line marks a deliberate elision: the
    blocks on either side of it may be apart, but each block must be exact
    (so no invented, edited or silently skipped lines);
  - each removed line ('-') must appear in the base file;
  - `line` must point inside that block in the head file.
Lines are compared with surrounding whitespace stripped.
Exit 0 = all snippets match; exit 1 = at least one mismatch; exit 2 = usage.
"""
import json
import subprocess
import sys


def file_lines(repo, rev, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"],
                       capture_output=True, text=True)
    return r.stdout.split("\n") if r.returncode == 0 else None


def main():
    if len(sys.argv) != 5:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    data_path, repo, base, head = sys.argv[1:]
    with open(data_path, encoding="utf-8") as f:
        snips = json.load(f).get("snips", {})
    problems = []
    for key, s in snips.items():
        path, body = s.get("path"), s.get("body", "")
        rows = [(l[:1], l[1:].strip()) for l in body.split("\n") if l]
        segments, cur = [], []
        for c, t in rows:
            if c == "~":
                if cur:
                    segments.append(cur)
                cur = []
            elif c in " !+":
                cur.append(t)
        if cur:
            segments.append(cur)
        old_side = [t for c, t in rows if c == "-"]
        head_lines = file_lines(repo, head, path)
        if head_lines is None:
            problems.append(f"{key}: {path} does not exist at head {head[:9]}")
            continue
        stripped = [l.strip() for l in head_lines]
        pos, spans = 0, []
        for n, seg in enumerate(segments, 1):
            found = -1
            for i in range(pos, len(stripped) - len(seg) + 1):
                if stripped[i:i + len(seg)] == seg:
                    found = i
                    break
            if found < 0:
                where = f" (block {n} of {len(segments)})" if len(segments) > 1 else ""
                problems.append(f"{key}: the ' '/'!'/'+' lines{where} are not contiguous in {path} at head - "
                                "a line was invented, edited, reordered or skipped without a '~' elision line")
                spans = None
                break
            spans.append((found + 1, found + len(seg)))
            pos = found + len(seg)
        if spans and not any(a <= s.get("line", 0) <= b for a, b in spans):
            shown = ", ".join(f"{a}-{b}" for a, b in spans)
            problems.append(f"{key}: line {s.get('line')} is outside the snippet's head lines {shown}")
        if old_side:
            base_lines = file_lines(repo, base, path)
            if base_lines is None:
                problems.append(f"{key}: {path} does not exist at base {base[:9]} but the snippet has '-' lines")
            else:
                have = {l.strip() for l in base_lines}
                for t in old_side:
                    if t not in have:
                        problems.append(f"{key}: removed line not found in base {path}: {t[:80]}")
    if problems:
        print("SNIPPETS DO NOT MATCH THE CODE:")
        for p in problems:
            print("  - " + p)
        return 1
    print(f"all {len(snips)} snippets match {head[:9]} (base {base[:9]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
