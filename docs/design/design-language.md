# Design language

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review; owner sign-off for new colour roles or vocabulary
- **Builds on:** [Design philosophy](design-philosophy.md), [Brand aesthetics](brand-aesthetics.md)
- **Implemented by:** [Design system](design-system.md)

## What this is

The design language is the vocabulary and grammar of the interface: layout, shape, colour roles, type roles, iconography, motion, states and words. It says what each part **means**. The [design system](design-system.md) implements it in tokens and components; this document is what those must express.

## Current state

The [ADR-011 implementation notes](../architecture/adr/ADR-011-design-system.md) define conventions for buttons, fields, switches, tooltips, dialogs and tabs. Not yet defined:

- colour roles beyond accent, focus and error;
- the vocabulary for status, authority and provenance;
- diff colours, iconography and motion rules beyond one interaction duration;
- voice and tone, and data formats.

## Layout grammar

- **Regions.** Title bar, tab strip, panes, optional side panels, status bar and overlays. Placement rules are in [information architecture](information-architecture.md#placement-rule).
- **The terminal grid is protected.** Chrome never covers terminal cells, except overlays the user summoned (search, command palette, selection preview).
- **Spacing scale.** 4, 8, 16, 24 and 32 px (`--space-xs` to `--space-xl` at the default 16 px root size).
- **Density.** Chrome rows target 32 px. Pointer targets are at least 24×24 px (WCAG 2.5.8); prefer 32 px.

## Shape and line

- **Radii.** `--radius-control` (0.4rem) for controls; `--radius-panel` (0.75rem) for dialogs and floating panels; square edges for regions that tile with the terminal.
- **Lines.** 1px `--border` hairlines separate regions; never double borders. Focus and selection use outlines, so layout does not shift.
- **Elevation.** Only overlays (menus, tooltips, dialogs, the command palette) use `--elevation-overlay`.

## Colour roles

Colour is a signal, not decoration.

| Role      | Meaning                                  | Token                                                     |
| --------- | ---------------------------------------- | --------------------------------------------------------- |
| Accent    | Primary action, current selection, brand | `--accent` (exists)                                       |
| Focus     | Keyboard focus only                      | `--focus` (exists)                                        |
| Error     | Failure or destructive action            | `--error` (exists)                                        |
| Warning   | Needs attention but has not failed       | `--warning` (proposed)                                    |
| Success   | Completed as expected; used sparingly    | `--success` (proposed)                                    |
| Reported  | Metadata reported by a shell or process  | `--info` (proposed)                                       |
| Diff      | Added, removed and changed content       | `--diff-add`, `--diff-remove`, `--diff-change` (proposed) |
| Authority | Native, restricted, agent, remote        | `--authority-*` (proposed)                                |

Rules:

- Never use colour alone; pair it with an icon, text or shape (WCAG 1.4.1).
- Success is quiet. A command that exits 0 gets no emphasis by default; only known failures show their exit code.
- Red is reserved for failure and destruction. It never decorates.
- Diff colours must stay distinguishable for common colour-vision deficiencies. Always pair them with `+` and `−` markers.

## Status vocabulary

Sessions and commands use the same words everywhere: UI, inspector, exports and docs.

| State           | Applies to       | Shown as                                                            |
| --------------- | ---------------- | ------------------------------------------------------------------- |
| Starting        | Session          | "Starting"                                                          |
| Running         | Session, command | "Running", with no perpetual animation                              |
| Succeeded       | Command          | No emphasis; "exit 0" in details                                    |
| Failed          | Command          | Error icon and "exit 1" (the actual code)                           |
| Interrupted     | Command          | "Interrupted (SIGINT)", with the actual signal                      |
| Status unknown  | Command          | "Status unknown", for example without shell integration             |
| Disconnected    | Session          | Warning icon and "Disconnected"                                     |
| Exited          | Session          | "Exited 0", or the actual code; history kept and marked as not live |
| Failed to start | Session          | Error icon and the reason                                           |

## Authority vocabulary

These are the four session types.

| Authority  | Badge                    | Meaning                                                          |
| ---------- | ------------------------ | ---------------------------------------------------------------- |
| Native     | "Native"                 | Runs with your user account's permissions. No sandbox.           |
| Restricted | "Restricted · _backend_" | Enforced by the named backend; fails closed if it is unavailable |
| Agent      | "Agent · _name_"         | An external agent session; its restrictions are shown alongside  |
| Remote     | "Remote · _host_"        | The remote account's authority; local sandboxing does not apply  |
| Unknown    | "Authority unknown"      | Cannot be determined; treat it as native                         |

Rules:

- A badge uses an icon and a label, never colour alone.
- Authority comes from the runtime, never from terminal output.
- "Native" is the normal case for your own shell. It is shown neutrally, not as an alarm.
- A Remote badge appears only for a managed connection. Typing `ssh` in a native shell leaves the session native, because the app cannot verify the remote side.

## Provenance vocabulary

Provenance says where a fact came from.

| Provenance | Meaning                                              | Visual                                                           |
| ---------- | ---------------------------------------------------- | ---------------------------------------------------------------- |
| Verified   | Recorded by the app's runtime or broker              | Plain text, no qualifier                                         |
| Reported   | From shell integration, an OSC sequence or a process | "Reported" tag or dotted underline; the tooltip names the source |
| Inferred   | Computed by analysis or a model                      | "Inferred" tag; dashed lines in graphs                           |
| Unknown    | No data                                              | The word "unknown"; never blank                                  |

## Typography roles

| Role     | Font                                                                   | Use                                                          |
| -------- | ---------------------------------------------------------------------- | ------------------------------------------------------------ |
| UI       | `--font-ui`                                                            | Labels, menus, messages                                      |
| Literal  | `--font-mono`                                                          | Commands, paths, IDs, hashes, exit codes, keyboard shortcuts |
| Terminal | `--font-mono` (GNOME's monospace font) unless the user chooses another | The terminal grid only                                       |

- **Font choice.** System fonts are the default. Settings › Appearance lets the user choose other fonts for the UI and for monospace text. The picker recommends Nerd Fonts, marks them as recommended and lists installed ones first: a Nerd Font Mono variant for the terminal and literal data, which keeps icon glyphs one cell wide, and a Nerd Font Propo variant for the UI. When none is installed, it says how to install one.

- Body text at 1rem; `--text-small` (0.85rem) for secondary chrome.
- Headings are rare: the app has few page titles.
- Use tabular figures (`font-variant-numeric: tabular-nums`) for durations, counts and times that update or line up.

## Iconography

- One icon set, line style, on a 16 px grid in chrome. **Open question:** GNOME's symbolic icons for native consistency, or a general set such as Lucide (ISC licence) for coverage. Check licence and coverage before choosing, and record the choice in the [ADR-011 notes](../architecture/adr/ADR-011-design-system.md).
- Icon-only buttons have an accessible name and a tooltip.
- No sparkle icon for AI. AI features are labelled by what they do.

## Motion

- Motion exists for **continuity** (where did this panel come from?) and **feedback**, never decoration.
- Durations: `--duration-interaction` (120 ms) for state changes; at most 200 ms for panels. Both are zero when reduced motion is requested.
- Never animate the terminal grid or scrolling output.
- No perpetual spinners for long-running processes; show a static "Running" state. Use a spinner only for short waits caused by a user action, and a progress bar only when progress is real.

## Voice and tone

- **Plain and specific.** Say what happened and what to do next. Use sentence case and no exclamation marks.
- **Error messages** say what failed, why if known, and what the user can do: "Couldn't start bash: /usr/bin/bash was not found. Check the shell path in this profile."
- **No safety claims.** Avoid "secure", "safe" and "protected" unless naming the verified mechanism: "Restricted by nono: network blocked".
- **Consistent nouns.** Use the glossary in [information architecture](information-architecture.md#glossary).
- **Uncertainty in words.** "Unknown", "reported by the shell", "inferred".
- **Confirmations** name the consequence, and buttons are verbs: "Close tab? vim is still running." with **Close tab** and **Cancel**, not "OK".

## Data formats

| Data                         | Format                                                                                    |
| ---------------------------- | ----------------------------------------------------------------------------------------- |
| Times in the UI              | Local time, following GNOME's 12- or 24-hour clock setting                                |
| Times in details and exports | Full timestamp with time zone, ISO 8601                                                   |
| Durations                    | "850 ms", "4.2 s", "3 min 12 s"                                                           |
| Exit status                  | "exit 1"; signals by name, for example "SIGINT"                                           |
| Paths                        | Monospace; `~` for the home folder in compact views; the full path in details and exports |
| File sizes                   | Decimal units ("1.4 MB"), following Ubuntu's units policy                                 |
| Counts                       | Thousands separators for the current locale                                               |
