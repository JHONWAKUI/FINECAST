
create table if not exists branches(id serial primary key, code text unique not null, name text not null);
create table if not exists products(id serial primary key, code text unique not null, name text not null, category text, unit_cogs numeric);
create table if not exists product_aliases(id bigserial primary key, branch_id int references branches(id) on delete cascade, product_id int references products(id) on delete cascade, alias text not null, sku text, unique(branch_id,product_id));
create table if not exists import_history(id serial primary key, filename text, imported_at timestamptz default now(), rows_total int, rows_ok int, rows_failed int, status text, error_report text);
create table if not exists sales_daily(id bigserial primary key, sale_date date not null, branch_id int references branches(id), product_id int references products(id), qty int not null check(qty>=0), revenue numeric not null, cogs numeric, import_id int references import_history(id), unique(sale_date,branch_id,product_id));
create index if not exists idx_sales_date on sales_daily(sale_date);
create table if not exists sales_agg(id bigserial primary key, grain text not null check(grain in ('W','M')), sale_date date not null, branch_id int references branches(id), product_id int references products(id), qty int not null, revenue numeric not null, cogs numeric, import_id int references import_history(id), unique(grain,sale_date,branch_id,product_id));
create table if not exists forecast_runs(id serial primary key, created_at timestamptz default now(), target text, model text, horizon_days int, train_end date, mape numeric, rmse numeric, mae numeric, branch_id int, product_id int, grain text default 'D', window_days int, category text);
create table if not exists forecast_results(id bigserial primary key, run_id int references forecast_runs(id) on delete cascade, ds date not null, yhat numeric not null, yhat_lower numeric, yhat_upper numeric);
create table if not exists forecast_jobs(id serial primary key, created_at timestamptz default now(), status text not null default 'running', result jsonb, error text);
insert into branches(code,name) values('KUTISARI','Kutisari'),('DUPAK','Dupak'),('PUTAT','Putat'),('KEBRAON','Kebraon') on conflict(code) do nothing;

do $$ declare t text; begin
 foreach t in array array['branches','products','product_aliases','import_history','sales_daily','sales_agg','forecast_runs','forecast_results','forecast_jobs'] loop
  execute format('alter table %I enable row level security',t);
  execute format('drop policy if exists read_auth on %I',t); execute format('create policy read_auth on %I for select to authenticated using (true)',t);
 end loop;
 foreach t in array array['branches','products'] loop
  execute format('drop policy if exists update_auth on %I',t); execute format('create policy update_auth on %I for update to authenticated using (true)',t);
 end loop; end $$;
