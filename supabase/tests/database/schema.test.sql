begin;
-- start from empty tables so the synthetic seed does not interfere
delete from public.admins;
delete from auth.users;
delete from public.households;
delete from public.login_attempts;
select plan(25);

select has_table('public', 'households', 'households exists');
select has_table('public', 'rsvps', 'rsvps exists');
select has_table('public', 'admins', 'admins exists');
select has_table('public', 'login_attempts', 'login_attempts exists');
select col_is_unique('public', 'households', 'phone_e164', 'phone is unique');
select hasnt_column('public', 'rsvps', 'party_mode', 'rsvps has no party_mode');
select hasnt_column('public', 'rsvps', 'headcount', 'rsvps has no headcount');

select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'other', 'single', 1)$$,
  '23514', null, 'side other rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', null, 'single', 1)$$,
  '23502', null, 'null side rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'group', 2)$$,
  '23514', null, 'invite type group rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', null, 1)$$,
  '23502', null, 'null invite type rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'single', null)$$,
  '23502', null, 'null invited count rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '07700900001', 'groom', 'single', 1)$$,
  '23514', null, 'phone without plus rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'whole_family', 0)$$,
  '23514', null, 'whole_family count 0 rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'whole_family', 51)$$,
  '23514', null, 'whole_family count 51 rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'couple', 1)$$,
  '23514', null, 'couple count 1 rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'couple', 3)$$,
  '23514', null, 'couple count 3 rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900001', 'groom', 'single', 2)$$,
  '23514', null, 'single count 2 rejected');
select lives_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900100', 'groom', 'whole_family', 1)$$,
  'whole_family count 1 accepted');
select lives_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900101', 'groom', 'whole_family', 50)$$,
  'whole_family count 50 accepted');
select lives_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900102', 'groom', 'couple', 2)$$,
  'couple count 2 accepted');
select lives_ok(
  $$insert into public.households (surname, phone_e164, side, invite_type, invited_count) values ('T', '+447700900103', 'groom', 'single', 1)$$,
  'single count 1 accepted');

delete from public.households;
insert into public.households (id, surname, phone_e164, side, invite_type, invited_count)
values ('00000000-0000-0000-0000-000000000001', '  Testsurname ', '+447700900002', 'groom', 'whole_family', 4);

select is((select surname_key from public.households), 'testsurname', 'surname_key is lower and trimmed');

insert into public.rsvps (household_id, attending)
values ('00000000-0000-0000-0000-000000000001', true);
select throws_ok(
  $$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000001', false)$$,
  '23505', null, 'second rsvp for household rejected');
select throws_ok(
  $$insert into public.rsvps (household_id) values ('00000000-0000-0000-0000-000000000001')$$,
  '23502', null, 'rsvp without attending rejected');

select * from finish();
rollback;
