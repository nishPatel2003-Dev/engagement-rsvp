begin;
delete from public.admins;
delete from auth.users;
delete from public.households;
delete from public.login_attempts;
select plan(8);

insert into public.households (id, surname, phone_e164, side, invite_type, invited_count)
values ('00000000-0000-0000-0000-0000000000c1', 'Test', '+447700900020', 'groom', 'whole_family', 4);
insert into public.rsvps (household_id, attending, updated_at)
values ('00000000-0000-0000-0000-0000000000c1', true, now() - interval '1 day');
update public.rsvps set attending = false;
select ok((select updated_at > now() - interval '1 hour' from public.rsvps), 'update bumps updated_at');

select throws_ok($$insert into public.login_attempts (succeeded) values (false)$$, '23514', null, 'rejects both identifiers null');
select throws_ok($$insert into public.login_attempts (phone_e164, succeeded) values ('abc', false)$$, '23514', null, 'rejects bad phone');

update public.households set invited_count = 50;
select is((select invited_count from public.households), 50, 'whole_family 50 accepted');
select throws_ok($$update public.households set invited_count = 51$$, '23514', null, 'whole_family 51 rejected');
select lives_ok($$insert into public.login_attempts (client_key, succeeded) values ('k', false)$$, 'client_key only accepted');

select ok(not has_function_privilege('anon', 'public.set_updated_at()', 'execute'), 'anon cannot execute set_updated_at');
select ok(not has_function_privilege('public', 'public.set_updated_at()', 'execute'), 'public cannot execute set_updated_at');
select * from finish();
rollback;
