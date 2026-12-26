# engagement-rsvp frontend design system

> **Owns:** usage rules for the frontend look and feel: token roles, type, components and guardrails.
> **Read when:** adding or restyling a page or component, choosing a colour or type size, or reviewing frontend work against the shared system.

Token values live only in the style source named below. Do not copy values into this
guide or into components; use the utility or variable that maps to the token.

<!-- factory:slot design-style-source -->
All token values (colour, type, spacing, paper textures, tilt angles, shadows,
animation frame rates) live only in `web/src/shared/styles/tokens.css` as CSS custom
properties; components use CSS Modules referencing them. Art assets live in
`web/src/assets/{paper,tape,doodles,bobble,photos}/`. Reference: the couple's own
reference video (not in the repo).

Approved libraries (installed when `web/` is scaffolded): `gsap` with ScrollTrigger
(scroll reveals, stepped stop-motion timelines), `@fontsource/*` (self-hosted fonts),
`react-i18next` + `i18next` (EN/GU keys), `@axe-core/playwright` (accessibility).
Not used: UI kits (MUI, Chakra and similar), Tailwind, Lottie, confetti libraries,
smooth-scroll hijacking.
<!-- /factory:slot -->

## Colour roles

<!-- factory:slot design-colour-roles -->
- **Ground — deep warm red** (cherry / brick): the page itself. Never used for errors.
- **Paper — warm ivory / cream:** Polaroid borders, letters, invitation and RSVP
  cards; all body text sits on paper.
- **Ink — warm near-black brown:** text and doodle lines on paper; AA contrast.
- **Blush:** small paper scraps and tape; background only, never text.
- **Antique gold:** thin rules, stamps, motif details; never text on paper.
- **Leaf green:** floral doodles only; rare.
- **Status:** saved, locked-out, refused and deadline-passed states use ink plus an
  icon and wording on a paper note, never colour alone.
- **Admin data colours:** attending, declined, pending, groom side, bride side;
  admin site only.
- **Banned:** gradients, pink or purple, neon, glass/blur effects, generic beige.
<!-- /factory:slot -->

## Type

<!-- factory:slot design-type -->
Three voices, all self-hosted:

- **Whisper (script):** small handwritten captions and Polaroid notes. Latin: a
  vintage handwriting font (candidate *Homemade Apple*); Gujarati: *Mogra*. Never for
  facts, form labels or paragraphs.
- **Voice (serif):** names, section headings, the invitation card. *Rasa* (Latin and
  Gujarati), set editorially with generous size and tracking.
- **Facts (sans):** date, venue, time, form labels, buttons. *Hind Vadodara* (Latin
  and Gujarati).

Body text at least 16px; Gujarati gets more line height. Every font must render all
Gujarati copy before it ships.
<!-- /factory:slot -->

## Shell and pages

<!-- factory:slot design-shell -->
**Guest site: one scrolling page behind an envelope gate.**

0. **Envelope entrance:** a sealed letter on red; the guest enters phone and surname
   on it. On success a stop-motion celebration: seal cracks, flap opens, letter
   rises, a few marigold petals drift down frame by frame (about 2-3 s, tap to skip).
1. **Opening:** whisper caption, names in the serif, one large tilted Polaroid, date and city.
2. **A little bit of us:** scrapbook spread of Polaroids with editable captions and
   the relationship start date.
3. **The next chapter:** a photo, the bobble-head moment, handwritten text.
4. **The celebration:** vintage invitation card with marigold and bandhani details;
   venue, address and time from `event.json`.
5. **Will you be there?** The household RSVP on a paper card ("Save me a seat ♡"),
   then a confirmation note and Update RSVP.
6. **Closing:** sign-off, a final Polaroid, the short-form date.

The EN | ગુજ toggle is a small paper tab pinned to a corner. A guest who already
responded lands at section 5 with a "your RSVP is saved" note.

- **Layout:** one column at phone width with deliberate asymmetry (Polaroids tilted
  between -4° and +4°, overlaps, varied margins); desktop widens spreads into a
  two-page scrapbook. No horizontal scroll at 360px.
- **Admin site:** plain and practical, English only, same fonts and colours, no
  scrapbook decoration.
<!-- /factory:slot -->

## Components

<!-- factory:slot design-components -->
- `Envelope` (gate and entrance), `Polaroid` (photo, caption key, tilt, tape
  variant; a labelled placeholder until the real photo exists), `Tape`,
  `PaperScrap`, `Doodle`, `BobbleHead` (real photo head cut-out on a hand-drawn
  body, played from frames), `StopMotion` (frame sequence at 8-12 fps, scroll
  triggered), `Reveal` (stepped fade/slide on scroll), `InvitationCard`, `RsvpCard`,
  `PartySizePicker`, `PaperNote` (status with icon), `LanguageToggle`, `PaperButton`.
- Admin only: `DataTable`, `StatusChip`, `InviteLinkButton`, `CsvExportButton`.

**Animation rules:** motion is stepped (`steps()` or frame sequences), not smooth
easing. Each element animates once on entering view; no idle loops except a Polaroid
drift of at most 4px. No bouncing hearts, spinning rings, confetti cannons or random
floaters. With reduced motion on, everything renders in its final state and the
entrance is a simple cut.

**Doodle set** (one ink style, hand-drawn by the couple or commissioned; no AI-made
faces or art of the couple): Surat (Tapi river, kites, diamonds, chai glass); Anand
(milk churn, banyan tree, Charotar fields); London (red bus, phone box, Tower Bridge,
umbrella in rain); shared (marigolds, bandhani dots). At most 1-2 per spread.
<!-- /factory:slot -->

## Guardrails

<!-- factory:slot design-guardrails -->
Once `web/` exists:

1. Lint fails on raw colour values, gradients, `backdrop-filter` or `border-radius`
   above a small token value outside `tokens.css`.
2. An i18n test fails on key differences between `en.json` and `gu.json`, or visible
   text in a component that isn't an i18n key.
3. Playwright with axe fails on any AA violation on guest pages.
4. A reduced-motion test checks every section renders in its final state.

Allow-list: `tokens.css` only.
<!-- /factory:slot -->

## Accessibility

Meet WCAG AA contrast for text and 3:1 for interactive boundaries. Every status carries
a text or icon cue in addition to colour. Interactive elements are keyboard reachable
with a visible focus ring.

## Verification

<!-- factory:slot design-verification -->
Planned (real once `web/` exists): `npm --prefix web test`,
`npm --prefix web run lint`, `npm --prefix web run build`, and `npx playwright test`
at 360×740 and 1280×800 in both languages with reduced motion on and off. Plus a
manual walkthrough on a real phone, judged by the couple against the
[yardstick](../vision/vision.md#yardstick).
<!-- /factory:slot -->
