#!/usr/bin/env python3
"""Build a change risk map HTML from a data JSON file.

Usage: python3 -I build.py <data.json> <out.html>

Validates the data first and refuses to build when anything is wrong, so a
broken or invented card never reaches the reader. Exit 0 = built, 1 = invalid.
"""
import json
import re
import sys
from pathlib import Path

KINDS = {"branch", "data", "life", "surface", "effect"}
BADGES = {"ok", "warn", "risk"}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
PREFIXES = "+-! ~"


def validate(d):
    errs = []
    meta = d.get("meta", {})
    for k in ("title", "subtitle", "repoUrl", "sha"):
        if not meta.get(k):
            errs.append(f"meta.{k} is missing")
    if meta.get("sha") and not SHA_RE.match(meta["sha"]):
        errs.append("meta.sha must be the full 40-character commit SHA (get it with `git rev-parse <ref>`)")
    if meta.get("repoUrl", "").endswith("/"):
        errs.append("meta.repoUrl must not end with '/'")

    snips = d.get("snips", {})
    for key, s in snips.items():
        for k in ("path", "line", "title", "body"):
            if k not in s:
                errs.append(f"snips.{key}.{k} is missing")
        if not isinstance(s.get("line"), int) or s.get("line", 0) < 1:
            errs.append(f"snips.{key}.line must be a positive integer")
        for i, line in enumerate(str(s.get("body", "")).split("\n"), 1):
            if line and line[0] not in PREFIXES:
                errs.append(f"snips.{key}.body line {i} must start with '+', '-', '!', ' ' or '~' (elision)")

    node_ids = set()
    for lane in d.get("lanes", []):
        for n in lane.get("nodes", []):
            if n.get("id") in node_ids:
                errs.append(f"duplicate node id {n.get('id')}")
            node_ids.add(n.get("id"))
    if not node_ids:
        errs.append("lanes must contain at least one node")

    cards = d.get("cards", [])
    if not cards:
        errs.append("cards is empty; if nothing is risky, say so in the report instead of building a map")
    used_snips = set()
    for i, c in enumerate(cards, 1):
        where = f"cards[{i}] '{c.get('title', '?')}'"
        if c.get("kind") not in KINDS:
            errs.append(f"{where}: kind must be one of {sorted(KINDS)}")
        badge = c.get("badge", [])
        if len(badge) != 2 or badge[0] not in BADGES:
            errs.append(f"{where}: badge must be [one of {sorted(BADGES)}, text]")
        if not c.get("refs"):
            errs.append(f"{where}: needs at least one ref to a real diff hunk")
        for r in c.get("refs", []):
            if r not in snips:
                errs.append(f"{where}: ref '{r}' has no snip")
            used_snips.add(r)
        for n in c.get("nodes", []):
            if n not in node_ids:
                errs.append(f"{where}: node '{n}' is not on the map")
        if not c.get("nodes"):
            errs.append(f"{where}: needs at least one map node")
        t = c.get("table")
        if t:
            width = len(t.get("head", []))
            for j, row in enumerate(t.get("rows", []), 1):
                if len(row) != width + 1 or row[-1] not in (0, 1):
                    errs.append(f"{where}: table row {j} must have {width} cells plus a trailing 0/1 changed flag")
        ev = c.get("evidence", {})
        if "tests" not in ev or not isinstance(ev["tests"], list):
            errs.append(f"{where}: evidence.tests must be a list (empty list = no test)")
        if not ev.get("revert"):
            errs.append(f"{where}: evidence.revert must say what reverting showed, or that it was not recorded")
    for m in d.get("minor", []):
        if m.get("ref") and m["ref"] not in snips:
            errs.append(f"minor ref '{m['ref']}' has no snip")
    return errs


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 1
    data_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    d = json.loads(data_path.read_text(encoding="utf-8"))
    errs = validate(d)
    if errs:
        print("INVALID - not built:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    template = (Path(__file__).resolve().parent.parent / "assets" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    title = d["meta"]["title"].replace("&", "&amp;").replace("<", "&lt;")
    html = template.replace("__TITLE__", title).replace("__DATA__", payload)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"built {out_path} ({len(d['cards'])} cards, {len(d['snips'])} snips)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
