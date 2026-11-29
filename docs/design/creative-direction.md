# Creative direction

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** owner sign-off
- **Builds on:** [Design philosophy](design-philosophy.md)

## What this is

Creative direction sets the intended experience: a north star, the mood, references and anti-references, and the few signature moments that should make lets-see recognisable. It turns the philosophy into a target people can picture and judge designs against.

It sits between the philosophy (why) and the concrete work: [brand aesthetics](brand-aesthetics.md) name the qualities, [visual identity](visual-identity.md) supplies the assets, and the [design language](design-language.md) and [design system](design-system.md) make it real. It is not a component specification or a logo.

## Current state

- No creative direction has been written down.
- [PR #314] replaces the agent-era tagline ("A workbench for developing, inspecting and securing AI agents") with ADR-016's description, "A terminal-first engineering workbench." That is an interim line until a tagline is chosen.
- The visual baseline in [PR #314] (DEV-003) is restrained: neutral surfaces, one blue accent, hairline borders and system fonts. This direction keeps that baseline.

## North star

> **A precision instrument for the command line: everything you see is something that happened.**

Proposed tagline, mapped to the product pillars of ADR-016 [#233]:

> **See what ran, what changed, and what it was allowed to do.**

- _What ran:_ terminal emulation and execution observability.
- _What changed:_ software change intelligence.
- _What it was allowed to do:_ execution security.

## Experience goals

| Pillar                  | People should feel                                 | What makes it true on screen                                                              |
| ----------------------- | -------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Terminal emulation      | "It's fast, faithful and stays out of my way."     | The terminal fills the window; typing never waits; full-screen programs look right.       |
| Execution security      | "I know what this session can do."                 | Every session shows its authority and the actual enforcement; denials explain themselves. |
| Execution observability | "I can follow what happened."                      | Commands carry time, directory and exit status; the inspector shows provenance.           |
| Change intelligence     | "I can review changes calmly without losing work." | My edits are kept apart from a run's changes; uncertainty is labelled.                    |

## Mood

**Words:** precise, calm, candid, technical, native.

**References.** These are genres to learn from, not products to copy:

- Typographic terminals and man pages: text does the work, structure comes from alignment.
- Laboratory and test instruments: every reading has a unit and a source.
- Glass-cockpit conventions: colour is reserved for state and alerts, and salience follows urgency.
- GNOME and libadwaita restraint: quiet chrome, platform conventions, few surprises.
- Powerline-style segmented status lines (DEV-004 [#226]): dense, scannable context.

**Anti-references.** The product should never feel like:

- neon or "cyberpunk" glow, scanlines or glitch effects;
- glassmorphism, blur or decorative gradients;
- "AI sparkle" icons or rainbow gradients for AI features;
- gamified badges, streaks or confetti;
- dashboards full of numbers with no source;
- marketing language inside the app.

**Borrowed ideas.** Terax ([#370]–[#374]) and CyberGraph ([#375]) inform capabilities, not appearance. CyberGraph's neon report style does not fit the main window; if it is integrated, its pages open outside the main WebView, as ADR-031 [#375] notes.

## Signature moments

These are the few interactions that should feel distinctly lets-see. They deserve extra design and polish.

1. **The authority badge.** When a session starts, and in its tab and the status bar: native, restricted, agent or remote, backed by the actual enforcement ([#205], [#275]).
2. **Command-block copy.** Select earlier commands, see a live plain-text preview and copy them with their directory, time and failure status [#231].
3. **The truthful status bar.** Segments say "unknown" when they do not know, and mark reported values (DEV-004 [#226]).
4. **The safe review.** After an agent run, changes are separated from the user's own edits, uncertainty is labelled, and nothing is lost [#305].

## Direction by milestone

| Milestone | Creative focus                                                                                            |
| --------- | --------------------------------------------------------------------------------------------------------- |
| M0        | Tokens and themes (PR #314), wordmark, removal of agent-era copy                                          |
| M1        | The terminal's own look: font, palette, cursor and selection must be faultless before anything decorative |
| M2        | Command-block visuals: gutter, selection, clipboard preview                                               |
| M3        | Daily-driver polish: tabs, panes, status bar, settings                                                    |
| M4–M5     | Authority, enforcement and agent-session visuals                                                          |
| M6–M7     | Diff, editor, file, Git and graph views in the same language                                              |

## How creative decisions are made

- Proposals come as pull requests with screenshots in both themes at the default window size (900×620), taken in the target WebKitGTK on Ubuntu 26.04 LTS [#168].
- The owner approves changes to the north star, mood, references and signature moments.
- Revisit this document at each milestone exit.

## Open questions

- The final tagline wording.
- Whether the welcome screen survives once the app opens straight into a terminal (M1). Proposed: replace it with a terminal and a short, dismissible first-run hint.

[#168]: https://github.com/xavieryeo/lets-see/issues/168
[#205]: https://github.com/xavieryeo/lets-see/issues/205
[#226]: https://github.com/xavieryeo/lets-see/issues/226
[#231]: https://github.com/xavieryeo/lets-see/issues/231
[#233]: https://github.com/xavieryeo/lets-see/issues/233
[#275]: https://github.com/xavieryeo/lets-see/issues/275
[#305]: https://github.com/xavieryeo/lets-see/issues/305
[#370]: https://github.com/xavieryeo/lets-see/issues/370
[#374]: https://github.com/xavieryeo/lets-see/issues/374
[#375]: https://github.com/xavieryeo/lets-see/issues/375
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
