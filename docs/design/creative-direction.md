# Creative direction

## North star

> **Observability-first AI-aware Terminal Emulator**

## Experience goals

| Pillar             | People should feel                             | What makes it true on screen                                                        |
| ------------------ | ---------------------------------------------- | ----------------------------------------------------------------------------------- |
| Terminal emulation | "It's fast, faithful and stays out of my way." | The terminal fills the window; typing never waits; full-screen programs look right. |
| Execution security | "I know what this session can do."             | The session shows its authority, as reported by the runtime.                        |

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
- marketing language inside the app.

## Signature moments

These are the interactions that should feel distinctly SeeHow. They deserve extra design and polish.

1. **The authority badge.** When the session starts, and in its tab and the status bar: "Native", backed by what the runtime reports.
2. **The truthful status bar.** Segments say "unknown" when they do not know, and mark reported values.
