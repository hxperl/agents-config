#!/usr/bin/env python3
"""Extract schema.json from a PostgreSQL database with its migrations applied.

Requires an explicit host, port and database through flags or PGHOST, PGPORT and
PGDATABASE. Use a private Unix socket from fresh_pg.sh, or opt in to a dedicated
TCP listener on a non-default port. Use ~/.pgpass for authentication if needed.
Reads the PostgreSQL catalog and optional migration count/latest version.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
TEXT_TYPES = r"text|character varying(?:\(\d+\))?"
INTEGER_TYPES = r"smallint|integer|bigint"
ARRAY = re.compile(r"ANY\s*\((.*)\)", re.DOTALL)


def unparenthesize(value):
    while value.startswith("(") and value.endswith(")"):
        value = value[1:-1].strip()
    return value


def parse_literals(value, pattern, *, array):
    values = []
    while match := pattern.match(value):
        values.append(next(part for part in match.groups() if part is not None).replace("''", "'"))
        tail = value[match.end():].strip()
        if not tail:
            return values
        if not array or not tail.startswith(","):
            break
        value = tail[1:].lstrip()
    return None


def check_values(check):
    """Recognize a whole single-column equality or finite ANY(ARRAY[...]) CHECK."""
    kind = check["type"]
    if kind in {"text", "character varying"} or check["enum"]:
        cast = f"(?:{TEXT_TYPES}|{re.escape(kind)})" if check["enum"] else f"(?:{TEXT_TYPES})"
        literal = re.compile(rf"'((?:[^'\\]|'')*)'(?:\s*::\s*{cast})?")
        column_cast = r"(?:::text)?"
    elif kind in {"smallint", "integer", "bigint"}:
        cast = f"(?:{INTEGER_TYPES})"
        literal = re.compile(rf"(?:'(-?\d+)'\s*::\s*{cast}|(-?\d+)(?:\s*::\s*{cast})?)")
        column_cast = ""
    else:
        return None

    identifier = re.escape(check["identifier"])
    column = rf"(?:{identifier}|\({identifier}\)){column_cast}"
    expression_text = check["expression"].strip()
    comparison = re.compile(rf"{column}\s*=\s*(.+)", re.DOTALL)
    expression = comparison.fullmatch(expression_text)
    while expression is None and expression_text.startswith("(") and expression_text.endswith(")"):
        expression_text = expression_text[1:-1].strip()
        expression = comparison.fullmatch(expression_text)
    if expression is None:
        return None
    value = expression[1].strip()
    array = ARRAY.fullmatch(value)
    if array:
        value = re.sub(rf"\s*::\s*{cast}\[\]\s*$", "", array[1].strip())
        brackets = re.fullmatch(r"ARRAY\[(.*)\]", unparenthesize(value), re.DOTALL)
        if brackets is None:
            return None
        value = brackets[1].strip()
    return parse_literals(value, literal, array=bool(array))


def add_check_values(schema, categorical):
    by_column = {}
    for check in schema.pop("checks"):
        if not categorical.search(check["column"]):
            continue
        values = check_values(check)
        if values is None:
            continue
        key = check["table"], check["column"]
        if key in by_column:
            by_column[key] = [value for value in by_column[key] if value in values]
        else:
            by_column[key] = list(dict.fromkeys(values))

    for table in schema["tables"]:
        qualified = f"{table['schema']}.{table['name']}"
        for column in table["columns"]:
            key = qualified, column["name"]
            if key in by_column:
                column["checkValues"] = by_column[key]
    return len(by_column)


def psql(connection, extra):
    command = ["psql", "-X", "-w", "-qAt", "-v", "ON_ERROR_STOP=1", *connection, *extra]
    # Address and service aliases can override or add parameters to an explicit connection.
    env = os.environ.copy()
    for key in ("PGHOSTADDR", "PGSERVICE", "PGOPTIONS"):
        env.pop(key, None)
    try:
        result = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
    except OSError:
        sys.exit("could not run psql; verify that it is installed")
    if result.returncode:
        sys.exit(f"psql failed (exit {result.returncode}); verify the connection and read permissions")
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--host", default=os.environ.get("PGHOST"))
    parser.add_argument("--port", default=os.environ.get("PGPORT"), type=int)
    parser.add_argument("--user", default=os.environ.get("PGUSER"))
    parser.add_argument("--dbname", default=os.environ.get("PGDATABASE"))
    parser.add_argument("--allow-tcp", action="store_true", help="allow an explicit TCP host on a non-default port")
    parser.add_argument("--db-schema", "--schema", action="append", metavar="NAME",
                        help="schema to map, repeat for multiple schemas (default public)")
    parser.add_argument("--migrations-table", help="schema.table that records applied migrations")
    parser.add_argument("--migrations-column", default="version")
    parser.add_argument("--backend-commit")
    parser.add_argument("--app-commit")
    parser.add_argument("--check-columns", default=r"(^|_)(status|state|phase|role|kind|type|source)(_|$)",
                        help="only columns matching this regex get CHECK allowed values")
    args = parser.parse_args()
    if not args.host or args.port is None or not args.dbname:
        parser.error("set --host, --port and --dbname or their PG environment equivalents explicitly")
    if not 0 < args.port <= 65535 or args.port == 5432:
        parser.error("use a valid non-default PostgreSQL port; port 5432 is refused")
    if any(mark in args.host for mark in (",", "=", "://")) or any(mark in args.dbname for mark in ("=", "://")):
        parser.error("use a single plain host or absolute socket directory and a plain database name")
    unix_socket = args.host.startswith("/")
    if unix_socket:
        try:
            socket_dir = Path(args.host).stat()
        except OSError:
            parser.error("the explicit Unix socket directory is unavailable")
        if (not stat.S_ISDIR(socket_dir.st_mode) or socket_dir.st_uid != os.getuid()
                or socket_dir.st_mode & (stat.S_IWGRP | stat.S_IWOTH)):
            parser.error("use a dedicated Unix socket directory owned by your OS user and not writable by others")
    elif not args.allow_tcp:
        parser.error("use an absolute Unix socket directory or explicitly allow TCP with --allow-tcp")
    if args.migrations_table and not re.fullmatch(rf"{IDENT}(?:\.{IDENT})?", args.migrations_table):
        parser.error("--migrations-table must be a plain schema.table or table identifier")
    if not re.fullmatch(IDENT, args.migrations_column):
        parser.error("--migrations-column must be a plain column identifier")
    try:
        categorical = re.compile(args.check_columns, re.I)
    except re.error:
        parser.error("--check-columns must be a valid regular expression")

    connection = [f"--host={args.host}", f"--port={args.port}", f"--dbname={args.dbname}"]
    if args.user:
        connection.append(f"--username={args.user}")
    namespaces = list(dict.fromkeys(args.db_schema or ["public"]))
    transport = "Unix socket" if unix_socket else "TCP"
    print(f"extracting over {transport} on port {args.port}", file=sys.stderr)
    raw = psql(connection, ["-v", f"schema_names={json.dumps(namespaces)}", "-f", str(HERE / "extract_schema.sql")])
    schema = json.loads(raw)
    if set(namespaces) - {table["schema"] for table in schema["tables"]}:
        sys.exit("one or more requested schemas have no ordinary or partitioned tables")

    names = Counter(table["name"] for table in schema["tables"])
    table_keys = {f"{table['schema']}.{table['name']}": table["name"]
                  for table in schema["tables"] if names[table["name"]] == 1}
    for edge in schema["foreignKeys"]:
        edge["from"] = table_keys.get(edge["from"], edge["from"])
    if len(namespaces) == 1:
        schema["dbSchema"] = namespaces[0]
    else:
        schema["dbSchemas"] = namespaces

    if args.migrations_table:
        row = psql(connection, [
            "-c", "begin read only",
            "-c", f"select count(*) || '|' || coalesce(max({args.migrations_column})::text, '') from {args.migrations_table}",
            "-c", "commit",
        ])
        count, _, last = row.partition("|")
        schema["migrationCount"] = int(count)
        schema["lastMigration"] = last or None
    if args.backend_commit:
        schema["backendCommit"] = args.backend_commit
    if args.app_commit:
        schema["appCommit"] = args.app_commit

    with_values = add_check_values(schema, categorical)
    args.out.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{schema['tableCount']} tables · {len(schema['foreignKeys'])} foreign keys · "
          f"{with_values} columns with CHECK values · migrations {schema.get('migrationCount', 'n/a')} → {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
