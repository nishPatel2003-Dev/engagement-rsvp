begin;
select plan(22);

insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-0000000000a1', 'admin@example.com'),
  ('00000000-0000-0000-0000-0000000000b1', 'plain@example.com');
insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000a1');
insert into public.households (id, surname, phone_e164)
values ('00000000-0000-0000-0000-000000000001', 'Testsurname', '+447700900002');
insert into public.rsvps (household_id, attending, party_mode, headcount)
values ('00000000-0000-0000-0000-000000000001', true, 'fixed', 2);
insert into public.login_attempts (phone_e164, succeeded) values ('+447700900002', false);

select ok((select relrowsecurity from pg_class where oid = 'public.households'::regclass), 'RLS on households');
select ok((select relrowsecurity from pg_class where oid = 'public.rsvps'::regclass), 'RLS on rsvps');
select ok((select relrowsecurity from pg_class where oid = 'public.admins'::regclass), 'RLS on admins');
select ok((select relrowsecurity from pg_class where oid = 'public.login_attempts'::regclass), 'RLS on login_attempts');
select ok(
  (select proconfig @> array['search_path=""'] from pg_proc where oid = 'public.is_admin()'::regprocedure),
  'is_admin has a fixed search_path');

-- anon: denied everywhere
set local role anon;
select throws_ok($$select * from public.households$$, '42501', null, 'anon select households');
select throws_ok($$select * from public.rsvps$$, '42501', null, 'anon select rsvps');
select throws_ok($$select * from public.admins$$, '42501', null, 'anon select admins');
select throws_ok($$select * from public.login_attempts$$, '42501', null, 'anon select login_attempts');
select throws_ok($$insert into public.households (surname, phone_e164) values ('Anon', '+447700900003')$$, '42501', null, 'anon insert households');
select throws_ok($$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000001', false)$$, '42501', null, 'anon insert rsvps');
select throws_ok($$insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000b1')$$, '42501', null, 'anon insert admins');
select throws_ok($$insert into public.login_attempts (succeeded) values (true)$$, '42501', null, 'anon insert login_attempts');
reset role;

-- authenticated, not an admin: zero rows, writes fail
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000b1","role":"authenticated"}';
select is((select count(*)::int from public.households), 0, 'non-admin sees no households');
select is((select count(*)::int from public.rsvps), 0, 'non-admin sees no rsvps');
select is((select count(*)::int from public.admins), 0, 'non-admin sees no admins');
select is((select count(*)::int from public.login_attempts), 0, 'non-admin sees no login_attempts');
select throws_ok($$insert into public.households (surname, phone_e164) values ('Plain', '+447700900004')$$, '42501', null, 'non-admin insert households');
select throws_ok($$insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000b1')$$, '42501', null, 'non-admin cannot self-promote');
reset role;

-- admin: read and write households and rsvps
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}';
select lives_ok($$insert into public.households (id, surname, phone_e164) values ('00000000-0000-0000-0000-000000000002', 'Adminadded', '+447700900005')$$, 'admin inserts household');
select lives_ok($$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000002', false)$$, 'admin inserts rsvp');
select is((select count(*)::int from public.households), 2, 'admin sees households');
reset role;

select * from finish();
rollback;
