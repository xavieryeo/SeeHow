# Design language

## Layout grammar

- **Regions.** Title bar, tab strip, terminal pane, status bar and overlays. Placement rules are in [information architecture](information-architecture.md#placement-rule).
- **The terminal grid is protected.** The app UI never covers terminal cells, except overlays the user summoned, such as the app menu.
- **Spacing scale.** 4, 8, 16, 24 and 32 px (`--space-xs` to `--space-xl` at the default 16 px root size).
- **Density.** Rows in the app UI, such as tabs, menus and the status bar, target 32 px. Pointer targets are at least 24×24 px; prefer 32 px.

## Shape and line

- **Radii.** `--radius-control` (0.4rem) for controls; `--radius-panel` (0.75rem) for dialogs and floating panels; square edges for regions that tile with the terminal.
- **Lines.** 1px `--border` hairlines separate regions; never double borders. Focus and selection use outlines, so layout does not shift.
- **Elevation.** Only overlays (menus, tooltips, dialogs) use `--elevation-overlay`.

## Colour roles

Colour is a signal, not decoration.

| Role      | Meaning                                  | Token                |
| --------- | ---------------------------------------- | -------------------- |
| Accent    | Primary action, current selection, brand | `--accent`           |
| Focus     | Keyboard focus only                      | `--focus`            |
| Error     | Failure or destructive action            | `--error`            |
| Warning   | Needs attention but has not failed       | `--warning`          |
| Authority | Native                                   | `--authority-native` |

Rules:

- Never use colour alone; pair it with an icon, text or shape.
- Red is reserved for failure and destruction. It never decorates.

## Status vocabulary

Sessions use the same words everywhere: in the UI and in docs.

| State           | Shown as                                                            |
| --------------- | ------------------------------------------------------------------- |
| Starting        | "Starting"                                                          |
| Running         | "Running", with no perpetual animation                              |
| Disconnected    | Warning icon and "Disconnected"                                     |
| Exited          | "Exited 0", or the actual code; history kept and marked as not live |
| Failed to start | Error icon and the reason                                           |

## Authority vocabulary

| Authority | Badge               | Meaning                                                |
| --------- | ------------------- | ------------------------------------------------------ |
| Native    | "Native"            | Runs with your user account's permissions. No sandbox. |
| Unknown   | "Authority unknown" | Cannot be determined; treat it as native               |

Rules:

- A badge uses an icon and a label, never colour alone.
- Authority comes from the runtime, never from terminal output.
- "Native" is the normal case for your own shell. It is shown neutrally, not as an alarm.
- Typing `ssh` in a native shell leaves the session native, because the app cannot verify the remote side.

## Provenance vocabulary

Provenance says where a fact came from.

| Provenance | Meaning                           | Visual                                                           |
| ---------- | --------------------------------- | ---------------------------------------------------------------- |
| Verified   | Recorded by the app's runtime     | Plain text, no qualifier                                         |
| Reported   | From an OSC sequence or a process | "Reported" tag or dotted underline; the tooltip names the source |
| Unknown    | No data                           | The word "unknown"; never blank                                  |

## Typography roles

| Role     | Font          | Use                                             |
| -------- | ------------- | ----------------------------------------------- |
| UI       | `--font-ui`   | Labels, menus, messages                         |
| Literal  | `--font-mono` | Commands, paths, exit codes, keyboard shortcuts |
| Terminal | `--font-mono` | The terminal grid only                          |

- Body text at 1rem; `--text-small` (0.85rem) for secondary UI text.
- Headings are rare: the app has few page titles.
- Use tabular figures (`font-variant-numeric: tabular-nums`) for numbers that update or line up.

## Iconography

- One icon set, line style, on a 16 px grid in the app UI. The choice is recorded in the [ADR-011 notes](../architecture/adr/ADR-011-design-system.md) after a licence and coverage check.
- Icon-only buttons have an accessible name and a tooltip.

## Motion

- Motion exists for **continuity** (where did this panel come from?) and **feedback**, never decoration.
- Durations: `--duration-interaction` (120 ms) for state changes; at most 200 ms for panels. Both are zero when reduced motion is requested.
- Never animate the terminal grid or scrolling output.
- No perpetual spinners for long-running processes; show a static "Running" state. Use a spinner only for short waits caused by a user action, and a progress bar only when progress is real.

## Voice and tone

- **Plain and specific.** Say what happened and what to do next. Use sentence case and no exclamation marks.
- **Error messages** say what failed, why if known, and what the user can do: "Couldn't start zsh: /usr/bin/zsh was not found. Change your login shell with chsh, then retry."
- **No safety claims.** Avoid "secure", "safe" and "protected" unless naming the verified mechanism.
- **Consistent nouns.** Use the glossary in [information architecture](information-architecture.md#glossary).
- **Uncertainty in words.** "Unknown", "reported by the shell".
- **Confirmations** name the consequence, and buttons are verbs: "Quit SeeHow? vim is still running." with **Quit** and **Cancel**, not "OK".

## Data formats

| Data        | Format                                              |
| ----------- | --------------------------------------------------- |
| Exit status | "exit 1"; signals by name, for example "SIGINT"     |
| Paths       | Monospace; `~` for the home folder in compact views |

## Open questions

- Which icon set: GNOME's symbolic icons for native consistency, or a general set such as Lucide (ISC licence) for coverage?
