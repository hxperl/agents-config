#!/usr/bin/env python3
"""Build the single-file screen → API → table map (index.html).

    python3 -I build.py --schema schema.json --mapping mapping.json --out index.html
        [--site site.json] [--template ../assets/template.html]
        [--repo-root app=/path/to/app --repo-root backend=/path/to/backend]
        [--check]

Standard library only. The renderer is assets/template.html and is used as is:
every project-specific word (brand, labels, hub name, colours, patterns) comes
from the "site" settings: assets/site-defaults.json < mapping.json "site" < --site.
The page loads no external resources and opens from file://.
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import re
import stat
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
ACCESS = {"R", "W", "RW"}
EVIDENCE_LOCATION = re.compile(r"([^:\\]+):(\d+)(?:-(\d+))?")
DATA_SLOT = re.compile(r"__ERD_(SCHEMA|MAPPING|SITE)__")


def load(path: Path):
    def unique_object(pairs):
        value = dict(pairs)
        if len(value) != len(pairs):
            raise ValueError(f"{path}: duplicate JSON key")
        return value

    def invalid_constant(_):
        raise ValueError(f"{path}: JSON numbers must be finite")

    with path.open(encoding="utf-8") as handle:
        value = json.load(handle, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def merge(base, override):
    """Deep-merge dictionaries; any other value in override replaces base."""
    if not isinstance(base, dict) or not isinstance(override, dict):
        return copy.deepcopy(override)
    out = copy.deepcopy(base)
    for key, value in override.items():
        out[key] = merge(out[key], value) if key in out else copy.deepcopy(value)
    return out


def embed(value) -> str:
    """JSON for a <script type="application/json"> block: compact, UTF-8, no raw '<'."""
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")


class Problems:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.refs_checked = 0
        self.unregistered_repos: set[str] = set()

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def check_ref(ref, where: str, roots: dict[str, Path], problems: Problems) -> None:
    if not isinstance(ref, dict) or not isinstance(ref.get("location"), str):
        problems.error(f"{where}: evidence must be an object with repo and location")
        return
    repo = ref.get("repo")
    match = EVIDENCE_LOCATION.fullmatch(ref["location"])
    if not isinstance(repo, str) or not repo.strip() or not match:
        problems.error(f"{where}: evidence needs a repo alias and relative file:line")
        return
    file_part, first, last = match.groups()
    relative = Path(file_part)
    if relative.is_absolute() or file_part.startswith("~/") or ".." in relative.parts:
        problems.error(f"{where}: evidence path must stay under its repository root")
        return
    start, end = int(first), int(last or first)
    if not 1 <= start <= end:
        problems.error(f"{where}: invalid evidence line range {ref['location']}")
        return
    if repo not in roots:
        problems.unregistered_repos.add(repo)
        return
    problems.refs_checked += 1
    root = roots[repo]
    target = (root / relative).resolve()
    if root not in target.parents or not target.is_file():
        problems.error(f"{where}: {repo}:{ref['location']} — file not found within its repository root")
        return
    with target.open(encoding="utf-8", errors="replace") as handle:
        total = sum(1 for _ in handle)
    if end > total:
        problems.error(f"{where}: {repo}:{ref['location']} — line out of range (file has {total})")


def validate(schema, mapping, site, roots, problems: Problems) -> None:
    tables = schema.get("tables")
    if not isinstance(tables, list) or not tables:
        problems.error("schema.tables must be a non-empty list")
        return
    table_name_counts = Counter(table["name"] for table in tables)
    qualified_keys = {}
    columns_of = {}
    legacy_namespace = schema.get("dbSchema") or site["dbSchema"]
    for table in tables:
        name = table["name"]
        namespace = table.get("schema", legacy_namespace)
        if not all(isinstance(part, str) and part and "." not in part for part in (name, namespace)):
            problems.error(f"schema table {name}: schema and table names must be nonempty and contain no dots")
            continue
        qualified = f"{namespace}.{name}"
        if qualified in qualified_keys:
            problems.error(f"schema table {qualified}: duplicate qualified table name")
            continue
        key = name if table_name_counts[name] == 1 else qualified
        qualified_keys[qualified] = key
        cols = table.get("columns")
        if not isinstance(cols, list):
            problems.error(f"schema table {key}: columns must be a list")
            cols = []
        fields = [col["name"] for col in cols]
        columns_of[key] = set(fields)
        if len(fields) != len(columns_of[key]):
            problems.error(f"schema table {key}: duplicate column names")
        primary_key = table.get("primaryKey")
        if not isinstance(primary_key, list):
            problems.error(f"schema table {key}: primaryKey must be a list (may be empty)")
        elif set(primary_key) - columns_of[key] or len(set(primary_key)) != len(primary_key):
            problems.error(f"schema table {key}: primary key has unknown or duplicate columns")
    table_names = set(columns_of)
    selected_schemas = {name.partition(".")[0] for name in qualified_keys}
    if schema.get("tableCount") not in (None, len(tables)):
        problems.warn(f"schema.tableCount {schema.get('tableCount')} != {len(tables)} tables")
    external = set(schema.get("externalTargets") or [])

    def check_edge(edge, where, *, allow_external=False):
        source, target = edge.get("from"), edge.get("to", "")
        origin = qualified_keys.get(source, source)
        if origin not in table_names:
            problems.error(f"{where}: unknown origin table {source}")
        left, right = edge.get("fromColumns"), edge.get("toColumns")
        if not isinstance(left, list) or not isinstance(right, list) or not left or len(left) != len(right):
            problems.error(f"{where}: fromColumns and toColumns must have matching nonzero lengths")
            return
        if origin in table_names:
            for col in left:
                if col not in columns_of[origin]:
                    problems.error(f"{where}: {source}.{col} missing")
        if not isinstance(target, str) or not re.fullmatch(r"[^.]+\.[^.]+", target):
            problems.error(f"{where}: target must be schema-qualified, e.g. {legacy_namespace}.orders")
            return
        destination = qualified_keys.get(target)
        if destination is None:
            if not allow_external or (target not in external and target.partition(".")[0] in selected_schemas):
                problems.error(f"{where}: unknown target {target}")
            elif target not in external:
                problems.warn(f"{where}: target {target} is outside the selected schemas and missing from externalTargets")
        else:
            for col in right:
                if col not in columns_of[destination]:
                    problems.error(f"{where}: {target}.{col} missing")

    for fk in schema.get("foreignKeys") or []:
        check_edge(fk, f"foreign key {fk.get('name')}", allow_external=True)

    domains = mapping.get("domains") or []
    domain_ids = [domain.get("id") for domain in domains]
    if not domain_ids:
        problems.error("mapping.domains must list at least one domain")
    if len(set(domain_ids)) != len(domain_ids):
        problems.error("mapping.domains has duplicate ids")
    for domain in domains:
        if not domain.get("title"):
            problems.error(f"domain {domain.get('id')}: title is required")
    domain_set = set(domain_ids)

    meta = mapping.get("tables") or {}
    for name in columns_of:
        entry = meta.get(name)
        if not isinstance(entry, dict):
            problems.error(f"mapping.tables is missing {name} (every schema table needs domain + description)")
            continue
        if entry.get("domain") not in domain_set:
            problems.error(f"mapping.tables.{name}: domain {entry.get('domain')!r} is not in mapping.domains")
        if not entry.get("description"):
            problems.warn(f"mapping.tables.{name}: description is empty")
    for name in meta:
        if name not in table_names:
            problems.warn(f"mapping.tables.{name}: not in schema (ignored by the page; delete it)")

    groups = mapping.get("screenGroups") or []
    group_ids = {group.get("id") for group in groups}
    screens = mapping.get("screens") or []
    screen_ids = [screen.get("id") for screen in screens]
    if len(set(screen_ids)) != len(screen_ids):
        problems.error("mapping.screens has duplicate ids")
    for group in groups:
        if not group.get("title"):
            problems.error(f"screen group {group.get('id')}: title is required")
        if group.get("domain") is not None and group["domain"] not in domain_set:
            problems.warn(f"screen group {group.get('id')}: domain {group['domain']} is not in mapping.domains (no colour)")
        if not any(screen.get("group") == group.get("id") for screen in screens):
            problems.error(f"screen group {group.get('id')}: has no screens")
    for screen in screens:
        where = f"screen {screen.get('id')}"
        if screen.get("group") not in group_ids:
            problems.error(f"{where}: group {screen.get('group')!r} is not in mapping.screenGroups")
        if not screen.get("title"):
            problems.error(f"{where}: title is required")
        if screen.get("source") is not None:
            check_ref(screen["source"], where, roots, problems)
        apis = screen.get("apis")
        if not isinstance(apis, list):
            problems.error(f"{where}: apis must be a list (may be empty)")
            continue
        for index, api in enumerate(apis):
            api_where = f"{where} api[{index}] {api.get('method')} {api.get('path')}"
            if not api.get("method") or not api.get("path"):
                problems.error(f"{api_where}: method and path are required")
            if api.get("verification", "catalog") not in ("sample", "followup", "catalog"):
                problems.error(f"{api_where}: verification must be sample, followup or catalog")
            if not isinstance(api.get("route"), list):
                problems.error(f"{api_where}: route must be a list of evidence")
            for ref in api.get("route") or []:
                check_ref(ref, api_where, roots, problems)
            for ref in [api.get("client")] if api.get("client") else []:
                check_ref(ref, api_where, roots, problems)
            for ref in (api.get("screenEvidence") or []) + (api.get("clientAlternatives") or []):
                check_ref(ref, api_where, roots, problems)
            if not isinstance(api.get("tables"), list):
                problems.error(f"{api_where}: tables must be a list")
                continue
            for use in api["tables"]:
                if use.get("table") not in table_names:
                    problems.error(f"{api_where}: unknown table {use.get('table')}")
                if use.get("access") not in ACCESS:
                    problems.error(f"{api_where}: access must be R, W or RW for {use.get('table')}")
                if not use.get("evidence"):
                    problems.error(f"{api_where}: {use.get('table')} has no evidence (no evidence, no link)")
                for ref in use.get("evidence") or []:
                    check_ref(ref, api_where, roots, problems)

    for relation in mapping.get("logicalRelations") or []:
        where = f"logical relation {relation.get('from')} → {relation.get('to')}"
        check_edge(relation, where)
        if not relation.get("evidence"):
            problems.error(f"{where}: evidence is required")
        for ref in relation.get("evidence") or []:
            check_ref(ref, where, roots, problems)

    for route in mapping.get("appRoutes") or []:
        for screen_id in route.get("screens") or []:
            if screen_id not in screen_ids:
                problems.error(f"app route {route.get('path')}: unknown screen {screen_id}")
        if route.get("source") is not None:
            check_ref(route["source"], f"app route {route.get('path')}", roots, problems)

    view = mapping.get("domainView") or {}
    for domain in view.get("domains") or []:
        if domain.get("id") not in domain_set:
            problems.warn(f"domainView domain {domain.get('id')}: not in mapping.domains (no tables, no colour)")
        if not domain.get("name"):
            problems.error(f"domainView domain {domain.get('id')}: name is required")
        for connection in domain.get("connections") or []:
            where = f"domainView {domain.get('id')} / {connection.get('title')}"
            for use in connection.get("tables") or []:
                if use.get("table") not in table_names:
                    problems.error(f"{where}: unknown table {use.get('table')}")
                if use.get("access") not in ACCESS:
                    problems.error(f"{where}: access must be R, W or RW")
            if not connection.get("evidence"):
                problems.error(f"{where}: evidence is required")
            for ref in connection.get("evidence") or []:
                check_ref(ref, where, roots, problems)
    hub = site.get("hub") or {}
    if hub.get("domain") and hub["domain"] not in domain_set:
        problems.error(f"site.hub.domain {hub['domain']!r} is not in mapping.domains")
    if site.get("defaultDomain") and site["defaultDomain"] not in domain_set:
        problems.error(f"site.defaultDomain {site['defaultDomain']!r} is not in mapping.domains")


def fill_defaults(mapping, site):
    """Supply optional renderer fields and append domains missing from the detailed view."""
    out = dict(mapping)
    out.setdefault("screenGroups", [])
    out.setdefault("screens", [])
    out.setdefault("logicalRelations", [])
    out.setdefault("appRoutes", [])
    out.setdefault("routeNotes", [])
    out.setdefault("coverage", "")
    out.setdefault("verification", {"summary": "", "notes": []})
    view = dict(out.get("domainView") or {})
    supplied = view.get("domains") or []
    supplied_ids = {domain["id"] for domain in supplied}
    view["domains"] = supplied + [
        {"id": domain["id"], "name": domain["title"], "summary": "", "owners": [], "connections": []}
        for domain in out["domains"] if domain["id"] not in supplied_ids
    ]
    view.setdefault("roles", [])
    out["domainView"] = view
    palette = site.get("palette") or ["#536a87"]
    domains = []
    for index, domain in enumerate(out.get("domains") or []):
        if not domain.get("color"):
            domain = {**domain, "color": palette[index % len(palette)]}
        domains.append(domain)
    out["domains"] = domains
    return out


def render(template: str, schema, mapping, site) -> str:
    def lookup(match: re.Match) -> str:
        value = site
        for part in match[1].split("."):
            value = value[part]
        return html.escape(str(value), quote=True)

    if Counter(DATA_SLOT.findall(template)) != {"SCHEMA": 1, "MAPPING": 1, "SITE": 1}:
        raise ValueError("template must have one slot for schema, mapping and site")
    payloads = {key: embed(value) for key, value in (("SCHEMA", schema), ("MAPPING", mapping), ("SITE", site))}
    return re.sub(r"\{\{([\w.]+)\}\}|__ERD_(SCHEMA|MAPPING|SITE)__",
                  lambda match: lookup(match) if match[1] else payloads[match[2]], template)


def write_output(path, page):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".erd-") as folder:
        temporary = Path(folder) / "index.html"
        temporary.write_text(page, encoding="utf-8")
        if path.exists():
            temporary.chmod(stat.S_IMODE(path.stat().st_mode))
        temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--mapping", required=True, type=Path)
    parser.add_argument("--out", type=Path, help="index.html to write (omit with --check)")
    parser.add_argument("--site", type=Path, help="extra site settings JSON, applied over mapping.site")
    parser.add_argument("--template", type=Path, default=ASSETS / "template.html")
    parser.add_argument("--defaults", type=Path, default=ASSETS / "site-defaults.json")
    parser.add_argument("--repo-root", action="append", default=[], metavar="REPO=PATH",
                        help="check evidence file:line for refs whose repo is REPO (repeatable)")
    parser.add_argument("--check", action="store_true", help="validate only, write nothing")
    args = parser.parse_args()
    if not args.check and not args.out:
        parser.error("--out is required unless --check")

    if not args.check:
        inputs = [args.schema, args.mapping, args.template, args.defaults]
        if args.site:
            inputs.append(args.site)
        if any(args.out.resolve() == input_path.resolve()
               or (args.out.exists() and input_path.exists() and args.out.samefile(input_path))
               for input_path in inputs):
            parser.error("--out must be separate from input files")

    schema = load(args.schema)
    mapping = load(args.mapping)
    site = load(args.defaults)
    site = merge(site, mapping.pop("site", None) or {})
    if args.site:
        site = merge(site, load(args.site))
    if not site.get("title"):
        brand = site.get("brand") or ""
        site["title"] = f"{brand} · {site['ui']['heroTitle']}" if brand else site["ui"]["heroTitle"]

    roots = {}
    for item in args.repo_root:
        repo, _, root = item.partition("=")
        if not repo or not root or not Path(root).is_dir():
            parser.error(f"--repo-root {item!r}: expected REPO=existing-directory")
        roots[repo] = Path(root).resolve()

    problems = Problems()
    validate(schema, mapping, site, roots, problems)
    if roots and problems.unregistered_repos:
        problems.warn("evidence file:line unchecked for unregistered repos: "
                      + ", ".join(sorted(problems.unregistered_repos)))
    for message in problems.warnings:
        print("warning:", message, file=sys.stderr)
    if problems.errors:
        for message in problems.errors[:200]:
            print("error:", message, file=sys.stderr)
        print(f"{len(problems.errors)} error(s); nothing written", file=sys.stderr)
        return 2

    mapping = fill_defaults(mapping, site)
    screens = mapping.get("screens") or []
    links = sum(len(api["tables"]) for screen in screens for api in screen["apis"])
    print(f"tables {len(schema['tables'])} · foreign keys {len(schema.get('foreignKeys') or [])} · "
          f"domains {len(mapping['domains'])} · screens {len(screens)} · screen→table links {links} · "
          f"logical relations {len(mapping['logicalRelations'])} · warnings {len(problems.warnings)}"
          + (f" · evidence file:line checked {problems.refs_checked}" if roots else ""))
    if args.check:
        return 0
    page = render(args.template.read_text(encoding="utf-8"), schema, mapping, site)
    write_output(args.out, page)
    print(f"wrote {args.out} ({len(page.encode('utf-8')):,} bytes)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
        sys.exit(f"build.py: {error}")
