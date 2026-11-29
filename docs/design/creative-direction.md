# Creative direction

## North star

> **Observability-first AI-aware Terminal Emulator**

Proposed tagline, mapped to the product pillars:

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
- Restraint: a quiet app UI, platform conventions, few surprises.
- Powerline-style segmented status lines: dense, scannable context.

**Anti-references.** The product should never feel like:

- neon or "cyberpunk" glow, scanlines or glitch effects;
- "AI sparkle" icons or rainbow gradients for AI features;
- dashboards full of numbers with no source;
- marketing language inside the app.

## Signature moments

These are the few interactions that should feel distinctly SeeHow. They deserve extra design and polish.

1. **The authority badge.** When a session starts, and in its tab and the status bar: native, restricted, agent or remote, backed by the actual enforcement.
2. **Command-block copy.** Select earlier commands, see a live plain-text preview and copy them with their directory, time and failure status.
3. **The truthful status bar.** Segments say "unknown" when they do not know, and mark reported values.
4. **The safe review.** After an agent run, changes are separated from the user's own edits, uncertainty is labelled, and nothing is lost.
