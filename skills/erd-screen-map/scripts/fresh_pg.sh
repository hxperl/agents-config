#!/usr/bin/env bash
# fresh_pg.sh start <workdir> [port]  # print shell exports for the isolated DB
# fresh_pg.sh stop <workdir>
set -euo pipefail

command=${1:?start|stop}
root=${2:?workdir}
port=${3:-55432}
case "$command" in
  start)
    if [[ ! $port =~ ^[1-9][0-9]{0,4}$ ]] || (( port > 65535 || port == 5432 )); then
      echo "use a valid non-default PostgreSQL port; port 5432 is refused" >&2
      exit 2
    fi
    mkdir -p -- "$root"
    cd -- "$root"
    # mkdir claims the cluster before anything can overwrite existing cluster files.
    mkdir cluster
    socket=
    cleanup() {
      if pg_ctl -D cluster status >/dev/null 2>&1; then
        pg_ctl -D cluster -m fast -w stop >/dev/null || return
      fi
      if [[ -n "$socket" ]]; then rmdir -- "$socket"; fi
      rm -rf -- cluster
      rm -f -- socket-dir
    }
    trap cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    # A short, owner-only path also works when the checkout is deeply nested.
    socket=$(mktemp -d /tmp/erd-pg.XXXXXXXX)
    printf '%s\n' "$socket" > socket-dir
    initdb -D cluster -U postgres --encoding=UTF8 --locale=C --auth=trust > initdb.log 2>&1
    pg_ctl -D cluster -l postgres.log -w start \
      -o "-c listen_addresses='' -c unix_socket_directories=$socket -c unix_socket_permissions=0700 -p $port" > /dev/null
    unset PGHOSTADDR PGSERVICE PGOPTIONS
    psql -X -w -q -v ON_ERROR_STOP=1 -h "$socket" -p "$port" -U postgres -d postgres \
      -c 'create database erd_schema' > /dev/null
    trap - EXIT INT TERM
    printf 'unset PGHOSTADDR PGSERVICE PGOPTIONS\nexport PGHOST=%q PGPORT=%q PGUSER=postgres PGDATABASE=erd_schema\n' "$socket" "$port"
    ;;
  stop)
    cd -- "$root"
    socket=$(cat socket-dir)
    if [[ ! $socket =~ ^/tmp/erd-pg\.[a-zA-Z0-9]{8}$ ]]; then
      echo "unexpected socket directory in socket-dir" >&2
      exit 2
    fi
    pg_ctl -D cluster -m fast -w stop > /dev/null
    rmdir -- "$socket"
    rm -- socket-dir
    echo "stopped the isolated cluster"
    ;;
  *) echo "usage: fresh_pg.sh start|stop <workdir> [port]" >&2; exit 2 ;;
esac
