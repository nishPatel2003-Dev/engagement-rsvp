# engagement-rsvp frontend design system

> **Owns:** usage rules for the frontend look and feel: token roles, type, components and guardrails.
> **Read when:** adding or restyling a page or component, choosing a colour or type size, or reviewing frontend work against the shared system.

Token values live only in the style source named below. Do not copy values into this
guide or into components; use the utility or variable that maps to the token.

<!-- factory:slot design-style-source -->TODO(bootstrap): name the single token source file (and any upstream style reference) that owns token values.<!-- /factory:slot -->

## Colour roles

<!-- factory:slot design-colour-roles -->TODO(bootstrap): describe each colour role (primary, interactive boundary, status, data colours), what it is for and what it must not be used for. Roles and contrast rules only — no token values.<!-- /factory:slot -->

## Type

<!-- factory:slot design-type -->TODO(bootstrap): type scale roles, fonts and where they are loaded.<!-- /factory:slot -->

## Shell and pages

<!-- factory:slot design-shell -->TODO(bootstrap): app shell, navigation, page layout and spacing rules, and responsive behaviour.<!-- /factory:slot -->

## Components

<!-- factory:slot design-components -->TODO(bootstrap): shared components, their variants and when to use each; status is always shown through a component or labelled token so meaning never relies on colour alone.<!-- /factory:slot -->

## Guardrails

<!-- factory:slot design-guardrails -->TODO(bootstrap): the automated checks that enforce the system (for example a test failing on raw colour values) and their allow-list.<!-- /factory:slot -->

## Accessibility

Meet WCAG AA contrast for text and 3:1 for interactive boundaries. Every status carries
a text or icon cue in addition to colour. Interactive elements are keyboard reachable
with a visible focus ring.

## Verification

<!-- factory:slot design-verification -->TODO(bootstrap): the commands that test, lint and build the frontend, run from the project root.<!-- /factory:slot -->
