begin;
-- start from empty tables so the synthetic seed does not interfere
delete from public.admins;
delete from auth.users;
delete from public.households;
delete from public.login_attempts;
select plan(53);

insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-0000000000a1', 'admin@example.com'),
  ('00000000-0000-0000-0000-0000000000b1', 'plain@example.com');
insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000a1');
insert into public.households (id, surname, phone_e164, side, invite_type, invited_count)
values ('00000000-0000-0000-0000-000000000001', 'Testsurname', '+447700900002', 'groom', 'couple', 2);
insert into public.rsvps (household_id, attending)
values ('00000000-0000-0000-0000-000000000001', true);
insert into public.login_attempts (phone_e164, succeeded) values ('+447700900002', false);

select ok((select relrowsecurity from pg_class where oid = 'public.households'::regclass), 'RLS on households');
select ok((select relrowsecurity from pg_class where oid = 'public.rsvps'::regclass), 'RLS on rsvps');
select ok((select relrowsecurity from pg_class where oid = 'public.admins'::regclass), 'RLS on admins');
select ok((select relrowsecurity from pg_class where oid = 'public.login_attempts'::regclass), 'RLS on login_attempts');
select ok(
  (select proconfig @> array['search_path=""'] from pg_proc where oid = 'public.is_admin()'::regprocedure),
  'is_admin has a fixed search_path');
select ok(
  (select proconfig @> array['search_path=""'] from pg_proc where oid = 'public.purge_login_attempts(interval)'::regprocedure),
  'purge_login_attempts has a fixed search_path');
select ok(
  not exists (
    select 1 from unnest(array['households','rsvps','admins','login_attempts']) t
    where has_table_privilege('authenticated', 'public.' || t, 'truncate')
       or has_table_privilege('authenticated', 'public.' || t, 'trigger')
       or has_table_privilege('authenticated', 'public.' || t, 'references')),
  'authenticated lacks truncate, trigger, references on existing tables');

-- Covers objects created by postgres (the migration role) only; supabase_admin's default ACL is unchanged.
create table public.zz_probe (id int);
select ok(not has_table_privilege('anon', 'public.zz_probe', 'select'), 'new table: anon has no select');
select ok(not has_table_privilege('authenticated', 'public.zz_probe', 'truncate'), 'new table: authenticated has no truncate');

-- anon: denied everywhere
set local role anon;
select throws_ok($$select * from public.households$$, '42501', null, 'anon select households');
select throws_ok($$select * from public.rsvps$$, '42501', null, 'anon select rsvps');
select throws_ok($$select * from public.admins$$, '42501', null, 'anon select admins');
select throws_ok($$select * from public.login_attempts$$, '42501', null, 'anon select login_attempts');
select throws_ok($$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('Anon', '+447700900003', 'groom', 'single', 1)$$, '42501', null, 'anon insert households');
select throws_ok($$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000001', false)$$, '42501', null, 'anon insert rsvps');
select throws_ok($$insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000b1')$$, '42501', null, 'anon insert admins');
select throws_ok($$insert into public.login_attempts (succeeded) values (true)$$, '42501', null, 'anon insert login_attempts');
select throws_ok($$update public.households set side = 'groom'$$, '42501', null, 'anon update households');
select throws_ok($$delete from public.households$$, '42501', null, 'anon delete households');
select throws_ok($$update public.rsvps set attending = false$$, '42501', null, 'anon update rsvps');
select throws_ok($$delete from public.rsvps$$, '42501', null, 'anon delete rsvps');
select throws_ok($$update public.admins set created_at = now()$$, '42501', null, 'anon update admins');
select throws_ok($$delete from public.admins$$, '42501', null, 'anon delete admins');
select throws_ok($$update public.login_attempts set succeeded = true$$, '42501', null, 'anon update login_attempts');
select throws_ok($$delete from public.login_attempts$$, '42501', null, 'anon delete login_attempts');
reset role;

-- authenticated, not an admin: zero rows, writes fail
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000b1","role":"authenticated"}';
select is((select count(*)::int from public.households), 0, 'authenticated without admin role is denied: sees no households');
select is((select count(*)::int from public.rsvps), 0, 'authenticated without admin role is denied: sees no rsvps');
select is((select count(*)::int from public.admins), 0, 'authenticated without admin role is denied: sees no admins');
select is((select count(*)::int from public.login_attempts), 0, 'authenticated without admin role is denied: sees no login_attempts');
select throws_ok($$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('Plain', '+447700900004', 'groom', 'single', 1)$$, '42501', null, 'authenticated without admin role is denied: insert households');
select throws_ok($$insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000b1')$$, '42501', null, 'authenticated without admin role is denied: cannot self-promote');
select is_empty($$update public.households set side = 'groom' returning 1$$, 'authenticated without admin role is denied: update households affects 0 rows');
select is_empty($$delete from public.households returning 1$$, 'authenticated without admin role is denied: delete households affects 0 rows');
select is_empty($$update public.rsvps set attending = false returning 1$$, 'authenticated without admin role is denied: update rsvps affects 0 rows');
select is_empty($$delete from public.rsvps returning 1$$, 'authenticated without admin role is denied: delete rsvps affects 0 rows');
select is_empty($$update public.admins set created_at = now() returning 1$$, 'authenticated without admin role is denied: update admins affects 0 rows');
select is_empty($$delete from public.admins returning 1$$, 'authenticated without admin role is denied: delete admins affects 0 rows');
select is_empty($$update public.login_attempts set succeeded = true returning 1$$, 'authenticated without admin role is denied: update login_attempts affects 0 rows');
select is_empty($$delete from public.login_attempts returning 1$$, 'authenticated without admin role is denied: delete login_attempts affects 0 rows');
select throws_ok($$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000001', false)$$, '42501', null, 'authenticated without admin role is denied: insert rsvps');
select throws_ok($$insert into public.login_attempts (succeeded) values (true)$$, '42501', null, 'authenticated without admin role is denied: insert login_attempts');
reset role;
select is((select count(*)::int from public.households), 1, 'households unchanged');
select is((select count(*)::int from public.rsvps where attending), 1, 'rsvps unchanged');
select is((select count(*)::int from public.admins), 1, 'admins unchanged');
select is((select count(*)::int from public.login_attempts where not succeeded), 1, 'login_attempts unchanged');

-- admin: read and write households and rsvps
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}';
select lives_ok($$insert into public.households (id, surname, phone_e164, side, invite_type, invited_count) values ('00000000-0000-0000-0000-000000000002', 'Adminadded', '+447700900005', 'bride', 'single', 1)$$, 'admin inserts household');
select lives_ok($$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000002', false)$$, 'admin inserts rsvp');
select is((select count(*)::int from public.households), 2, 'admin sees households');
select lives_ok($$update public.households set side = 'bride' where id = '00000000-0000-0000-0000-000000000001'$$, 'admin updates side');
select lives_ok($$update public.households set invited_count = 2, invite_type = 'couple' where id = '00000000-0000-0000-0000-000000000001'$$, 'admin updates invite type and count');
select is((select count(*)::int from public.rsvps), 2, 'admin sees rsvps');
select lives_ok($$delete from public.households where id = '00000000-0000-0000-0000-000000000001'$$, 'admin deletes household');
select is((select count(*)::int from public.rsvps), 1, 'delete cascaded to the rsvp');
reset role;

select * from finish();
rollback;
