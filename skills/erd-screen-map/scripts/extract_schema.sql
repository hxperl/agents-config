-- Catalog extract for one PostgreSQL schema → JSON (one line).
-- Run through scripts/extract_schema.py, or by hand:
--   psql -X -qAt -v ON_ERROR_STOP=1 -v schema=public -f extract_schema.sql
-- Reads pg_catalog / information_schema only. No row data.
with catalog_tables as (
  select c.oid, n.nspname as schema, c.relname as name
  from pg_class c join pg_namespace n on n.oid = c.relnamespace
  where n.nspname = :'schema' and c.relkind in ('r', 'p')
), catalog_columns as (
  select t.oid,
    jsonb_agg(jsonb_build_object(
      'name', a.attname,
      'type', format_type(a.atttypid, a.atttypmod),
      'nullable', c.is_nullable = 'YES',
      'enum', (select jsonb_agg(e.enumlabel order by e.enumsortorder) from pg_enum e where e.enumtypid = a.atttypid)
    ) order by a.attnum) as columns
  from catalog_tables t
  join pg_attribute a on a.attrelid = t.oid and a.attnum > 0 and not a.attisdropped
  join information_schema.columns c on c.table_schema = t.schema and c.table_name = t.name and c.column_name = a.attname
  group by t.oid
), keys as (
  select con.oid, con.conname, con.contype, con.conrelid, con.confrelid,
    (select jsonb_agg(a.attname order by k.ord) from unnest(con.conkey) with ordinality k(num, ord)
      join pg_attribute a on a.attrelid = con.conrelid and a.attnum = k.num) as columns,
    (select jsonb_agg(a.attname order by k.ord) from unnest(con.confkey) with ordinality k(num, ord)
      join pg_attribute a on a.attrelid = con.confrelid and a.attnum = k.num) as target_columns
  from pg_constraint con join catalog_tables t on t.oid = con.conrelid
  where con.contype in ('p', 'f')
)
select jsonb_build_object(
  'extractedAt', to_char(clock_timestamp() at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'),
  'method', 'postgres_catalog',
  'postgres', current_setting('server_version'),
  'dbSchema', :'schema',
  'tableCount', (select count(*) from catalog_tables),
  'tables', (select coalesce(jsonb_agg(jsonb_build_object(
      'name', t.name, 'schema', t.schema, 'columns', c.columns,
      'primaryKey', coalesce((select columns from keys k where k.conrelid = t.oid and k.contype = 'p'), '[]'::jsonb)
    ) order by t.name), '[]'::jsonb)
    from catalog_tables t join catalog_columns c on c.oid = t.oid),
  'foreignKeys', (select coalesce(jsonb_agg(jsonb_build_object(
      'name', k.conname, 'from', t.name, 'fromColumns', k.columns,
      'to', target_ns.nspname || '.' || target.relname, 'toColumns', k.target_columns
    ) order by t.name, k.conname), '[]'::jsonb)
    from keys k join catalog_tables t on t.oid = k.conrelid
    join pg_class target on target.oid = k.confrelid
    join pg_namespace target_ns on target_ns.oid = target.relnamespace
    where k.contype = 'f'),
  'externalTargets', (select coalesce(jsonb_agg(distinct n.nspname || '.' || c.relname), '[]'::jsonb)
    from keys k join pg_class c on c.oid = k.confrelid join pg_namespace n on n.oid = c.relnamespace
    where k.contype = 'f' and n.nspname <> :'schema'),
  'checks', (select coalesce(jsonb_agg(jsonb_build_object('table', t.relname, 'check', pg_get_expr(c.conbin, c.conrelid))), '[]'::jsonb)
    from pg_constraint c join pg_class t on t.oid = c.conrelid join pg_namespace n on n.oid = t.relnamespace
    where n.nspname = :'schema' and t.relkind in ('r', 'p') and c.contype = 'c' and c.convalidated)
);
