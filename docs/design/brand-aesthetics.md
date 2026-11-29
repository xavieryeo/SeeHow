# Brand aesthetics

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** owner sign-off
- **Builds on:** [Creative direction](creative-direction.md)

## What this is

Brand aesthetics are the visual and emotional qualities that express the product: how lets-see should feel to look at and use. The creative direction says which experience we are aiming for; aesthetics name the qualities that produce it; the [visual identity](visual-identity.md) supplies the recognisable assets. Aesthetics are judged by eye, so this document also gives simple tests.

## Current state

[PR #314] already shows most of the intended qualities: neutral surfaces, one accent colour, hairline borders, system fonts, small control radii and very little ornament. Two things still read as a web page rather than a desktop tool: the large rounded cards (`--radius-panel`, 0.75rem) and the large display heading on the welcome screen. Both are reasonable for a welcome page and should not carry over to surfaces that tile with the terminal.

## Qualities

| Quality   | Is                                                         | Is not                                          |
| --------- | ---------------------------------------------------------- | ----------------------------------------------- |
| Precise   | Aligned grids, exact values with units, consistent spacing | Sterile or clinical                             |
| Calm      | Neutral chrome; colour reserved for meaning                | Dull or low in contrast                         |
| Candid    | Plain status; uncertainty visible                          | Alarmist, with red everywhere                   |
| Technical | Monospace for literal data: commands, paths, IDs           | Jargon in labels                                |
| Native    | GNOME conventions, system fonts, follows the OS theme      | A generic web dashboard                         |
| Dense     | Many sessions and records readable at once                 | Cramped; pointer targets stay at least 24×24 px |

## Visual qualities

- **Typography leads.** Hierarchy comes from weight, size and alignment, not boxes and colour.
- **Monochrome structure, semantic colour.** Neutrals build the structure. Colour signals the accent, status, authority or a diff, and nothing else.
- **Hairlines over shadows.** 1px borders separate regions. Shadows appear only on overlays that float above the terminal.
- **Restrained shape.** Small radii on controls; square edges on panels that tile with the terminal; larger radii only on dialogs and floating panels.
- **Motion for continuity only.** Short and purposeful, and off when the system asks for reduced motion.
- **Light and dark are equals.** Both themes are designed, reviewed and tested; neither is an afterthought.

## Quick tests

Use these when reviewing a screen.

1. **Greyscale.** Convert a screenshot to greyscale. Hierarchy and status still read, because icons and labels carry meaning, not colour alone.
2. **Squint.** The terminal is the dominant shape; chrome does not compete with it.
3. **Five seconds.** A newcomer can tell what kind of session this is and whether anything is wrong.
4. **Source.** Point at any number or status: can you say where it came from?
5. **Remove one thing.** If removing an element loses no information, remove it.

## Brand voice outside the app

README, release notes and any website follow the same qualities:

- plain and specific: say what it does, and what it does not do yet;
- evidence first: real screenshots, measured numbers with their environment;
- no superlatives, no "blazing fast", no "military-grade";
- fixture or demo data is labelled as such.

Voice inside the app is part of the [design language](design-language.md#voice-and-tone).

[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
