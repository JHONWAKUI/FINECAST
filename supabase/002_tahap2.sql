
alter table forecast_runs add column if not exists branch_id int, add column if not exists product_id int;

do $$ declare t text; begin
 foreach t in array array['branches','products'] loop
  execute format('create policy "write_auth_i" on %I for insert to authenticated with check (true)',t);
  execute format('create policy "write_auth_u" on %I for update to authenticated using (true)',t);
  execute format('create policy "write_auth_d" on %I for delete to authenticated using (true)',t);
 end loop; end $$;
create or replace function sales_series(p_start date,p_end date,p_branch int,p_product int,p_gran text)
returns table(ds date,revenue numeric,qty bigint,profit numeric) language sql stable security invoker as $$
 select date_trunc(case p_gran when 'W' then 'week' when 'M' then 'month' else 'day' end, sale_date)::date,
        sum(revenue), sum(qty), sum(revenue-coalesce(cogs,0))
 from sales_daily where sale_date between p_start and p_end
  and (p_branch is null or branch_id=p_branch) and (p_product is null or product_id=p_product)
 group by 1 order by 1 $$;
create or replace function compare_by(p_start date,p_end date,p_dim text)
returns table(name text,revenue numeric) language sql stable security invoker as $$
 select case when p_dim='product' then p.name else b.name end, sum(s.revenue)
 from sales_daily s join branches b on b.id=s.branch_id join products p on p.id=s.product_id
 where s.sale_date between p_start and p_end group by 1 order by 2 desc $$;
