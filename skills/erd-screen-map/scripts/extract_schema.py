#!/usr/bin/env python3
"""Extract schema.json from a PostgreSQL database that has every migration applied.

    python3 -I extract_schema.py --out schema.json \
        [--host /path/to/socket-dir --port 55432 --user postgres --dbname erd_schema] \
        [--db-schema public] [--migrations-table public.schema_migrations --migrations-column version] \
        [--backend-commit SHA] [--app-commit SHA] [--check-columns REGEX]

Connection: the --host/--port/--user/--dbname flags, else the usual PG* environment
variables. Pass no password on the command line; use a throwaway local cluster with
trust auth (scripts/fresh_pg.sh) or ~/.pgpass. The script prints the target before it
connects. It reads only pg_catalog/information_schema, never row data, except the
optional migration-tracking table (count and latest version).

Standard library only; needs the psql client on PATH.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?")

# A single-column "col = ANY (ARRAY['a','b'])" CHECK, as pg_get_expr prints `col IN ('a','b')`.
SIMPLE_IN = re.compile(r"\(+\(?(\w+)\)?(?:::text)?\s*=\s*ANY\s*\(\s*ARRAY\[([^\[\]]+)\](?:::text\[\])?\s*\)\)+", re.I)
LITERAL = re.compile(r"'([A-Za-z0-9_-]{1,48})'(?:::(?:text|character varying))?", re.I)


def psql(connection, extra):
    command = ["psql", "-X", "-qAt", "-v", "ON_ERROR_STOP=1", *connection, *extra]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"psql failed: {result.stderr.strip()[:500]}")
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--host")
    parser.add_argument("--port")
    parser.add_argument("--user")
    parser.add_argument("--dbname")
    parser.add_argument("--db-schema", default="public", help="schema to map (default public)")
    parser.add_argument("--migrations-table", help="schema.table that records applied migrations")
    parser.add_argument("--migrations-column", default="version")
    parser.add_argument("--backend-commit")
    parser.add_argument("--app-commit")
    parser.add_argument("--check-columns", default=r"(^|_)(status|state|phase|role|kind|type|source)(_|$)",
                        help="only columns matching this regex get CHECK allowed values")
    args = parser.parse_args()

    connection = []
    for flag, value in (("-h", args.host), ("-p", args.port), ("-U", args.user), ("-d", args.dbname)):
        if value:
            connection += [flag, value]
    target = {key: value for key, value in (
        ("host", args.host or os.environ.get("PGHOST", "(default)")),
        ("port", args.port or os.environ.get("PGPORT", "(default)")),
        ("user", args.user or os.environ.get("PGUSER", "(default)")),
        ("dbname", args.dbname or os.environ.get("PGDATABASE", "(default)")))}
    print("connecting to", " ".join(f"{k}={v}" for k, v in target.items()), file=sys.stderr)

    raw = psql(connection, ["-v", f"schema={args.db_schema}", "-f", str(HERE / "extract_schema.sql")])
    schema = json.loads(raw)
    checks = schema.pop("checks")

    if args.migrations_table:
        if not IDENT.fullmatch(args.migrations_table) or not IDENT.fullmatch(args.migrations_column):
            sys.exit("--migrations-table/--migrations-column must be plain identifiers")
        row = psql(connection, ["-c",
            f"select count(*) || '|' || coalesce(max({args.migrations_column})::text, '') from {args.migrations_table}"])
        count, _, last = row.partition("|")
        schema["migrationCount"] = int(count)
        schema["lastMigration"] = last or None
    if args.backend_commit:
        schema["backendCommit"] = args.backend_commit
    if args.app_commit:
        schema["appCommit"] = args.app_commit

    categorical = re.compile(args.check_columns, re.I)
    forms = defaultdict(set)
    for item in checks:
        match = SIMPLE_IN.fullmatch(item["check"].strip())
        if not match or not categorical.search(match[1]):
            continue
        choices = [LITERAL.fullmatch(value.strip()) for value in match[2].split(",")]
        if choices and all(choices):
            forms[item["table"], match[1]].add(tuple(choice[1] for choice in choices))
    with_values = 0
    for table in schema["tables"]:
        for column in table["columns"]:
            options = forms[table["name"], column["name"]]
            if len(options) == 1:
                column["checkValues"] = list(next(iter(options)))
                with_values += 1

    args.out.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{schema['tableCount']} tables · {len(schema['foreignKeys'])} foreign keys · "
          f"{with_values} columns with CHECK values · migrations {schema.get('migrationCount', 'n/a')} → {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
