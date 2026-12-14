#!/usr/bin/env bash
# Throwaway PostgreSQL cluster on a private Unix socket (no TCP listener), for applying
# migrations to an empty database and extracting the catalog.
#
#   fresh_pg.sh start <workdir> [port]   # initdb + start; prints the PG* exports to use
#   fresh_pg.sh stop  <workdir>
#
# Never touches a server already running on the host: the cluster lives in <workdir>/cluster,
# listens only on <workdir>/socket, and uses trust auth for the local OS user.
set -euo pipefail
command=${1:?start|stop}
root=$(cd "${2:?workdir}" && pwd)
port=${3:-55432}
cluster="$root/cluster"
socket="$root/socket"
case "$command" in
  start)
    if [ -e "$cluster" ]; then echo "refusing: $cluster exists (use a new workdir)" >&2; exit 1; fi
    mkdir -p "$socket"; chmod 700 "$socket"
    initdb -D "$cluster" -U postgres --encoding=UTF8 --locale=C --auth=trust > "$root/initdb.log" 2>&1
    pg_ctl -D "$cluster" -l "$root/postgres.log" -w start \
      -o "-c listen_addresses='' -c unix_socket_directories='$socket' -p $port" > /dev/null
    psql -X -q -h "$socket" -p "$port" -U postgres -d postgres -c "create database erd_schema" > /dev/null
    echo "export PGHOST='$socket' PGPORT=$port PGUSER=postgres PGDATABASE=erd_schema"
    ;;
  stop)
    pg_ctl -D "$cluster" -m fast -w stop > /dev/null
    echo "stopped $cluster"
    ;;
  *) echo "usage: fresh_pg.sh start|stop <workdir> [port]" >&2; exit 2 ;;
esac
