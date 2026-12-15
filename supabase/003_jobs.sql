
create table forecast_jobs(id serial primary key, created_at timestamptz default now(),
  status text not null default 'running', result jsonb, error text);
alter table forecast_jobs enable row level security;
create policy "read_auth" on forecast_jobs for select to authenticated using (true);
