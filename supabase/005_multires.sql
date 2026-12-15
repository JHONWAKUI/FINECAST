
create table sales_agg(id bigserial primary key, grain text not null check (grain in ('W','M')), sale_date date not null,
  branch_id int references branches(id), product_id int references products(id),
  qty int not null, revenue numeric not null, cogs numeric, import_id int references import_history(id),
  unique(grain,sale_date,branch_id,product_id));
alter table sales_agg enable row level security;
create policy "read_auth" on sales_agg for select to authenticated using (true);
alter table forecast_runs add column if not exists grain text default 'D', add column if not exists window_days int;
