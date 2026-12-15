
create table branches(id serial primary key, code text unique not null, name text not null);
create table products(id serial primary key, code text unique not null, name text not null, category text, unit_cogs numeric);
create table import_history(id serial primary key, filename text, imported_at timestamptz default now(),
  rows_total int, rows_ok int, rows_failed int, status text, error_report text);
create table sales_daily(id bigserial primary key, sale_date date not null,
  branch_id int references branches(id), product_id int references products(id),
  qty int not null check(qty>=0), revenue numeric not null, cogs numeric, import_id int references import_history(id),
  unique(sale_date,branch_id,product_id));
create index on sales_daily(sale_date);
create table forecast_runs(id serial primary key, created_at timestamptz default now(), target text, model text,
  horizon_days int, train_end date, mape numeric, rmse numeric, mae numeric);
create table forecast_results(id bigserial primary key, run_id int references forecast_runs(id) on delete cascade,
  ds date not null, yhat numeric not null, yhat_lower numeric, yhat_upper numeric);
create view v_sales_total with (security_invoker=on) as
  select sale_date as ds, sum(revenue) as revenue, sum(qty) as qty, sum(revenue-coalesce(cogs,0)) as profit
  from sales_daily group by sale_date order by sale_date;
create view v_branch_compare with (security_invoker=on) as
  select b.name as branch, sum(s.revenue) as revenue from sales_daily s join branches b on b.id=s.branch_id group by b.name;

do $$ declare t text; begin
 foreach t in array array['branches','products','import_history','sales_daily','forecast_runs','forecast_results'] loop
  execute format('alter table %I enable row level security',t);
  execute format('create policy "read_auth" on %I for select to authenticated using (true)',t);
 end loop; end $$;
