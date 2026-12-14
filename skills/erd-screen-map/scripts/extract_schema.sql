-- Catalog extract called by extract_schema.py with a JSON array in schema_names.
begin transaction isolation level repeatable read read only;
set local search_path to pg_catalog;
set local standard_conforming_strings to on;

with catalog_tables as (
  select c.oid, n.nspname as schema, c.relname as name
  from pg_class c join pg_namespace n on n.oid = c.relnamespace
  where n.nspname in (select jsonb_array_elements_text(:'schema_names'::jsonb)) and c.relkind in ('r', 'p')
), catalog_columns as (
  select t.oid,
    jsonb_agg(jsonb_build_object(
      'name', a.attname,
      'type', format_type(a.atttypid, a.atttypmod),
      'nullable', not (a.attnotnull or ty.typnotnull),
      'enum', (select jsonb_agg(e.enumlabel order by e.enumsortorder) from pg_enum e where e.enumtypid = case when ty.typtype = 'd' then ty.typbasetype else ty.oid end)
    ) order by a.attnum) as columns
  from catalog_tables t
  join pg_attribute a on a.attrelid = t.oid and a.attnum > 0 and not a.attisdropped
  join pg_type ty on ty.oid = a.atttypid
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
  'tableCount', (select count(*) from catalog_tables),
  'tables', (select coalesce(jsonb_agg(jsonb_build_object(
      'name', t.name, 'schema', t.schema, 'columns', coalesce(c.columns, '[]'::jsonb),
      'primaryKey', coalesce((select columns from keys k where k.conrelid = t.oid and k.contype = 'p'), '[]'::jsonb)
    ) order by t.schema collate "C", t.name collate "C"), '[]'::jsonb)
    from catalog_tables t left join catalog_columns c on c.oid = t.oid),
  'foreignKeys', (select coalesce(jsonb_agg(jsonb_build_object(
      'name', k.conname, 'from', t.schema || '.' || t.name, 'fromColumns', k.columns,
      'to', target_ns.nspname || '.' || target.relname, 'toColumns', k.target_columns
    ) order by t.schema collate "C", t.name collate "C", k.conname collate "C", k.oid), '[]'::jsonb)
    from keys k join catalog_tables t on t.oid = k.conrelid
    join pg_class target on target.oid = k.confrelid
    join pg_namespace target_ns on target_ns.oid = target.relnamespace
    where k.contype = 'f'),
  'externalTargets', (select coalesce(jsonb_agg(target order by target collate "C"), '[]'::jsonb)
    from (select distinct n.nspname || '.' || c.relname as target
      from keys k join pg_class c on c.oid = k.confrelid join pg_namespace n on n.oid = c.relnamespace
      where k.contype = 'f' and not exists (select 1 from catalog_tables t where t.oid = c.oid)) outside_map),
  'checks', (select coalesce(jsonb_agg(jsonb_build_object(
      'table', t.schema || '.' || t.name, 'column', a.attname, 'identifier', quote_ident(a.attname),
      'type', format_type(a.atttypid, null), 'enum', ty.typtype = 'e',
      'expression', pg_get_expr(k.conbin, k.conrelid)
    ) order by t.schema collate "C", t.name collate "C", k.conname collate "C"), '[]'::jsonb)
    from catalog_tables t
    join pg_constraint k on k.conrelid = t.oid and k.contype = 'c' and k.convalidated
    join pg_attribute a on a.attrelid = t.oid and a.attnum = k.conkey[1] and cardinality(k.conkey) = 1
    join pg_type ty on ty.oid = a.atttypid)
);

commit;
