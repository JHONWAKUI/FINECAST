
truncate sales_daily, sales_agg, forecast_results, forecast_runs, forecast_jobs, import_history, products, branches restart identity cascade;
insert into branches(code,name) values('KUTISARI','Kutisari'),('DUPAK','Dupak'),('PUTAT','Putat'),('KEBRAON','Kebraon');

create table if not exists product_aliases(id bigserial primary key, branch_id int references branches(id) on delete cascade,
  product_id int references products(id) on delete cascade, alias text not null, sku text, unique(branch_id,product_id));
alter table product_aliases enable row level security;
create policy "read_auth" on product_aliases for select to authenticated using (true);
