begin;
select plan(10);

select is((select count(*)::int from public.households), 6, 'six seeded households');
select is((select count(*)::int from public.households where phone_e164 ~ '^\+447700900[0-9]{3}$'), 6, 'every phone is in the Ofcom drama range');
select is((select count(*)::int from public.households where side = 'groom'), 3, 'three groom households');
select is((select count(*)::int from public.households where side = 'bride'), 2, 'two bride households');
select is((select count(*)::int from public.households where side is null), 1, 'one household without a side');
select is((select count(*)::int from public.rsvps), 3, 'three seeded rsvps');
select results_eq(
  $$select attending, party_mode, headcount from public.rsvps order by attending desc, party_mode$$,
  $$values (true, 'fixed'::text, 2), (true, 'whole_family'::text, 5), (false, null::text, null::int)$$,
  'rsvps cover fixed 2, whole_family 5 and not attending');
select results_eq(
  $$select h.phone_e164, h.side, r.attending, r.party_mode, r.headcount
    from public.households h left join public.rsvps r on r.household_id = h.id
    order by h.phone_e164$$,
  $$values
    ('+447700900001'::text, 'groom'::text, true,  'whole_family'::text, 5),
    ('+447700900002', 'groom', null::boolean, null::text, null::int),
    ('+447700900003', 'groom', null, null, null),
    ('+447700900004', 'bride', true, 'fixed', 2),
    ('+447700900005', 'bride', null, null, null),
    ('+447700900006', null, false, null, null)$$,
  'each phone maps to its side and rsvp');
select is((select count(*)::int from public.admins), 1, 'exactly one admin');
select is(
  (select u.email::text from public.admins a join auth.users u on u.id = a.user_id),
  'admin@example.com', 'the admin is admin@example.com');

select * from finish();
rollback;
