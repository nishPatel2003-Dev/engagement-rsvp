begin;
-- start from empty tables so the synthetic seed does not interfere
delete from public.admins;
delete from auth.users;
delete from public.households;
delete from public.login_attempts;
select plan(4);

insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-0000000000a1', 'admin@example.com'),
  ('00000000-0000-0000-0000-0000000000b1', 'plain@example.com');
insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000a1');
insert into public.login_attempts (phone_e164, succeeded, attempted_at) values
  ('+447700900010', false, now() - interval '31 days'),
  ('+447700900011', false, now() - interval '29 days');

set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000b1","role":"authenticated"}';
select throws_ok($$select public.purge_login_attempts()$$, '42501', null, 'authenticated without admin role is denied: purge fails');
reset role;

set local role anon;
select throws_ok($$select public.purge_login_attempts()$$, '42501', null, 'anon purge fails');
reset role;

set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}';
select is(public.purge_login_attempts(), 1, 'admin purge deletes one row');
select is((select phone_e164 from public.login_attempts), '+447700900011', 'the 29-day row is kept');
reset role;

select * from finish();
rollback;
