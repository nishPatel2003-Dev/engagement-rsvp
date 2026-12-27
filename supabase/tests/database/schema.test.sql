begin;
-- start from empty tables so the synthetic seed does not interfere
delete from public.admins;
delete from auth.users;
delete from public.households;
delete from public.login_attempts;
select plan(15);

select has_table('public', 'households', 'households exists');
select has_table('public', 'rsvps', 'rsvps exists');
select has_table('public', 'admins', 'admins exists');
select has_table('public', 'login_attempts', 'login_attempts exists');
select col_is_unique('public', 'households', 'phone_e164', 'phone is unique');

select throws_ok(
  $$insert into public.households (surname, phone_e164, side) values ('Testsurname', '+447700900001', 'other')$$,
  '23514', null, 'side other rejected');
select throws_ok(
  $$insert into public.households (surname, phone_e164) values ('Testsurname', '07700900001')$$,
  '23514', null, 'phone without plus rejected');

insert into public.households (id, surname, phone_e164)
values ('00000000-0000-0000-0000-000000000001', '  Testsurname ', '+447700900002');

select is((select surname_key from public.households), 'testsurname', 'surname_key is lower and trimmed');

select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000001', true, 'some', 2)$$,
  '23514', null, 'party_mode some rejected');
select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000001', true, 'fixed', 0)$$,
  '23514', null, 'fixed headcount 0 rejected');
select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000001', true, 'fixed', 9)$$,
  '23514', null, 'fixed headcount 9 rejected');
select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000001', true, 'whole_family', 0)$$,
  '23514', null, 'whole_family headcount 0 rejected');

insert into public.households (id, surname, phone_e164)
values ('00000000-0000-0000-0000-000000000003', 'Othersurname', '+447700900006');

insert into public.rsvps (household_id, attending, party_mode, headcount)
values ('00000000-0000-0000-0000-000000000001', true, 'fixed', 2);
select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000001', true, 'fixed', 3)$$,
  '23505', null, 'second rsvp for household rejected');

select throws_ok(
  $$insert into public.rsvps (household_id, attending) values ('00000000-0000-0000-0000-000000000003', true)$$,
  '23514', null, 'attending without party mode rejected');
select throws_ok(
  $$insert into public.rsvps (household_id, attending, party_mode, headcount) values ('00000000-0000-0000-0000-000000000003', false, 'fixed', 4)$$,
  '23514', null, 'not attending with party mode rejected');

select * from finish();
rollback;
