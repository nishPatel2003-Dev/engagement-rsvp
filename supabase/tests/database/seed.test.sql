begin;
select plan(13);

select is((select count(*)::int from public.households), 6, 'six seeded households');
select is((select count(*)::int from public.households where phone_e164 ~ '^\+447700900[0-9]{3}$'), 6, 'every phone is in the Ofcom drama range');
select is((select count(*)::int from public.households where side = 'groom'), 3, 'three groom households');
select is((select count(*)::int from public.households where side = 'bride'), 3, 'three bride households');
select is((select count(*)::int from public.households where invite_type = 'whole_family'), 2, 'two whole-family households');
select is((select count(*)::int from public.households where invite_type = 'couple'), 2, 'two couple households');
select is((select count(*)::int from public.households where invite_type = 'single'), 2, 'two single households');
select is((select count(*)::int from public.rsvps), 3, 'three seeded rsvps');
select is((select count(*)::int from public.rsvps where attending), 2, 'two attending');
select is((select count(*)::int from public.rsvps where not attending), 1, 'one not attending');
select results_eq(
  $$select h.phone_e164, h.side, h.invite_type, h.invited_count, r.attending
    from public.households h left join public.rsvps r on r.household_id = h.id
    order by h.phone_e164$$,
  $$values
    ('+447700900001'::text, 'groom'::text, 'whole_family'::text, 5, true),
    ('+447700900002', 'groom', 'couple', 2, null::boolean),
    ('+447700900003', 'groom', 'single', 1, null),
    ('+447700900004', 'bride', 'whole_family', 4, true),
    ('+447700900005', 'bride', 'couple', 2, null),
    ('+447700900006', 'bride', 'single', 1, false)$$,
  'each phone maps to side, invite type, invited count and rsvp');
select is((select count(*)::int from public.admins), 1, 'exactly one admin');
select is(
  (select u.email::text from public.admins a join auth.users u on u.id = a.user_id),
  'admin@example.com', 'the admin is admin@example.com');

select * from finish();
rollback;
