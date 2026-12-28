-- Synthetic seed: Ofcom drama-range phones and invented surnames only.
-- db reset recreates the schema first, so plain inserts are idempotent.

insert into public.households (id, surname, phone_e164, side, invite_type, invited_count) values
  ('00000000-0000-0000-0000-0000000000c1', 'Ashworth',  '+447700900001', 'groom', 'whole_family', 5),
  ('00000000-0000-0000-0000-0000000000c2', 'Bellamy',   '+447700900002', 'groom', 'couple', 2),
  ('00000000-0000-0000-0000-0000000000c3', 'Carrington','+447700900003', 'groom', 'single', 1),
  ('00000000-0000-0000-0000-0000000000c4', 'Delaney',   '+447700900004', 'bride', 'whole_family', 4),
  ('00000000-0000-0000-0000-0000000000c5', 'Ellerby',   '+447700900005', 'bride', 'couple', 2),
  ('00000000-0000-0000-0000-0000000000c6', 'Fairweather','+447700900006', 'bride', 'single', 1);

insert into public.rsvps (household_id, attending) values
  ('00000000-0000-0000-0000-0000000000c1', true),
  ('00000000-0000-0000-0000-0000000000c4', true),
  ('00000000-0000-0000-0000-0000000000c6', false);

-- Admin has no usable password or other auth columns needed for real sign-in; admin sign-in is set up with the admin site.
insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-0000000000ad', 'admin@example.com');
insert into public.admins (user_id) values ('00000000-0000-0000-0000-0000000000ad');
