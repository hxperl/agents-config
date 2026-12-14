-- Fictional example schema for the erd-screen-map skill (a small online shop).
create table customers (
  id uuid primary key,
  email text not null unique,
  display_name text,
  created_at timestamptz not null default now()
);
create table products (
  id uuid primary key,
  title text not null,
  price_cents integer not null,
  status text not null default 'active' check (status in ('draft', 'active', 'retired')),
  updated_at timestamptz not null default now()
);
create table orders (
  id uuid primary key,
  customer_id uuid not null references customers(id),
  status text not null check (status in ('pending', 'paid', 'shipped', 'cancelled')),
  last_viewed_product_id uuid,
  created_at timestamptz not null default now()
);
create table order_items (
  order_id uuid not null references orders(id) on delete cascade,
  product_id uuid not null references products(id),
  quantity integer not null check (quantity > 0),
  primary key (order_id, product_id)
);
create table schema_migrations (version text primary key, applied_at timestamptz not null default now());
insert into schema_migrations (version) values ('001_init.sql');
