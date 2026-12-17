-- Show the admin entry only to the owner's IP addresses.
-- Cosmetic gate: admin actions still require the admin login and RLS.

create table public.admin_ips (
  ip         text primary key,
  note       text,
  created_at timestamptz not null default now()
);
alter table public.admin_ips enable row level security;  -- no policies: invisible to clients

-- The caller's own IP as seen by the API gateway.
create or replace function public.client_ip()
returns text language sql stable set search_path = public as $$
  select trim(split_part(coalesce(
    nullif(current_setting('request.headers', true), '')::json ->> 'cf-connecting-ip',
    nullif(current_setting('request.headers', true), '')::json ->> 'x-forwarded-for',
    ''), ',', 1));
$$;

create or replace function public.is_admin_ip()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admin_ips where ip = public.client_ip());
$$;

grant execute on function public.client_ip() to anon, authenticated;
grant execute on function public.is_admin_ip() to anon, authenticated;
