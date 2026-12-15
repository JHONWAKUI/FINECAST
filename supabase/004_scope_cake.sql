
insert into branches(code,name) values('KUTISARI','Kutisari'),('DUPAK','Dupak'),('PUTAT','Putat'),('KEBRAON','Kebraon') on conflict(code) do nothing;
create or replace function sales_series(p_start date,p_end date,p_branch int,p_product int,p_gran text)
returns table(ds date,revenue numeric,qty bigint,profit numeric) language sql stable security invoker as $$
 select date_trunc(case p_gran when 'W' then 'week' when 'M' then 'month' else 'day' end, sale_date)::date,
        sum(revenue), sum(qty), sum(case when cogs is not null then revenue-cogs end)
 from sales_daily where sale_date between p_start and p_end
  and (p_branch is null or branch_id=p_branch) and (p_product is null or product_id=p_product)
 group by 1 order by 1 $$;
