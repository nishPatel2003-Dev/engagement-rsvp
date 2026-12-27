create table public.households (
  id uuid primary key default gen_random_uuid(),
  surname text not null,
  surname_key text generated always as (lower(btrim(surname))) stored,
  phone_e164 text not null unique
    constraint households_phone_e164_format check (phone_e164 ~ '^\+[1-9][0-9]{7,14}$'),
  side text constraint households_side_check check (side in ('groom', 'bride')),
  invite_sent_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.rsvps (
  household_id uuid primary key references public.households (id) on delete cascade,
  attending boolean not null,
  party_mode text constraint rsvps_party_mode_check check (party_mode in ('whole_family', 'fixed')),
  headcount integer,
  updated_at timestamptz not null default now(),
  constraint rsvps_attending_mode_check check (
    (attending and party_mode is not null) or (not attending and party_mode is null)
  ),
  constraint rsvps_headcount_check check (
    (party_mode is null and headcount is null)
    or (party_mode = 'fixed' and headcount between 1 and 8)
    or (party_mode = 'whole_family' and headcount between 1 and 50)
  )
);

create table public.admins (
  user_id uuid primary key references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);

create table public.login_attempts (
  id bigint generated always as identity primary key,
  phone_e164 text
    constraint login_attempts_phone_e164_format check (phone_e164 ~ '^\+[1-9][0-9]{7,14}$'),
  client_key text,
  succeeded boolean not null,
  attempted_at timestamptz not null default now(),
  constraint login_attempts_identifier_check check (phone_e164 is not null or client_key is not null)
);

create index login_attempts_phone_attempted_idx on public.login_attempts (phone_e164, attempted_at);
create index login_attempts_client_attempted_idx on public.login_attempts (client_key, attempted_at);

alter table public.households enable row level security;
alter table public.rsvps enable row level security;
alter table public.admins enable row level security;
alter table public.login_attempts enable row level security;

revoke all on all tables in schema public from anon;
revoke all on all sequences in schema public from anon;
revoke truncate, trigger, references on all tables in schema public from authenticated;

alter default privileges for role postgres in schema public revoke all on tables from anon;
alter default privileges for role postgres in schema public revoke all on sequences from anon;
alter default privileges for role postgres in schema public revoke execute on functions from anon, public;
alter default privileges for role postgres in schema public revoke truncate, trigger, references on tables from authenticated;

create function public.set_updated_at()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
begin
  new.updated_at := clock_timestamp();
  return new;
end;
$$;

revoke execute on function public.set_updated_at() from public, anon;

create trigger rsvps_set_updated_at before update on public.rsvps
  for each row execute function public.set_updated_at();

create function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (select 1 from public.admins where user_id = (select auth.uid()));
$$;

revoke execute on function public.is_admin() from public, anon;
grant execute on function public.is_admin() to authenticated;

create function public.purge_login_attempts(retain interval default '30 days')
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  deleted integer;
begin
  if not (select public.is_admin()) then
    raise exception 'admin only' using errcode = '42501';
  end if;
  delete from public.login_attempts where attempted_at < now() - retain;
  get diagnostics deleted = row_count;
  return deleted;
end;
$$;

revoke execute on function public.purge_login_attempts(interval) from public, anon;
grant execute on function public.purge_login_attempts(interval) to authenticated;

create policy households_admin_select on public.households for select to authenticated using ((select public.is_admin()));
create policy households_admin_insert on public.households for insert to authenticated with check ((select public.is_admin()));
create policy households_admin_update on public.households for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
create policy households_admin_delete on public.households for delete to authenticated using ((select public.is_admin()));

create policy rsvps_admin_select on public.rsvps for select to authenticated using ((select public.is_admin()));
create policy rsvps_admin_insert on public.rsvps for insert to authenticated with check ((select public.is_admin()));
create policy rsvps_admin_update on public.rsvps for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
create policy rsvps_admin_delete on public.rsvps for delete to authenticated using ((select public.is_admin()));

create policy admins_admin_select on public.admins for select to authenticated using ((select public.is_admin()));

create policy login_attempts_admin_select on public.login_attempts for select to authenticated using ((select public.is_admin()));
create policy login_attempts_admin_delete on public.login_attempts for delete to authenticated using ((select public.is_admin()));
