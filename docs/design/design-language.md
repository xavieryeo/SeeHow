# Design language

## Design scales

| Design property  | Recommended scale                                |
| ---------------- | ------------------------------------------------ |
| Spacing          | 4 / 8 / 12 / 16 / 20 / 24 / 28 / 32 px           |
| Row density      | 24 / 32 / 40 px                                  |
| Corner radius    | 0 / 2 / 4 / 6 / 8 / 12 / 16 px                   |
| Border thickness | 1 / 2 px                                         |
| Icon stroke      | 1.5 px                                           |
| Icon size        | 12 / 16 / 20 / 24 px                             |
| Curvature        | Concentric where applicable                      |
| Corner geometry  | Circular by default, continuous where beneficial |

## Layout grammar

- **Regions.** Title bar, tab strip, terminal pane, status bar and overlays. Placement rules are in [information architecture](information-architecture.md#placement-rule).
- **The terminal grid is protected.** The app UI never covers terminal cells, except overlays the user summoned, such as the app menu.
- **Spacing.** Use `--space-4` through `--space-32` for gaps and padding. Each token is named for its size in px at the default 16 px root size.
- **Row density.** Tabs, menus and the status bar default to 32 px rows. Use 24 px for compact rows and 40 px for spacious rows.

## Shape and line

- **Lines.** Separate adjoining regions with a single 1 px `--border` line. Use a 2 px outline for focus or selection so layout stays fixed.
- **Elevation.** Only overlays (menus, tooltips, dialogs) use `--elevation-overlay`.

### Geometric relationships and concentricity

**Borrow Apple's mathematical discipline rather than its styling.** Choose a shape by how its corners relate to the control and its surroundings.

- **Fixed-radius shapes.** Use rounded rectangles for compact desktop controls. Their 6 px corner radius (`--radius-control`) stays the same as the control grows wider. Dialogs and floating panels use `--radius-panel` (12 px). Regions that tile with the terminal have square edges.
- **Capsules.** Reserve pills for prominent actions. Each end is a semicircle with a radius of half the button height. When width and height are equal, the shape is a circle.
- **Concentric shapes.** When one rounded edge follows another, keep the gap even around the bend. For circular corners, subtract the inset from the outer radius, down to a minimum of 0. A 12 px outer radius with a 4 px inset gives an 8 px inner radius.

Use circular corners by default. Choose a continuous curve when the transition from a straight edge into a corner should be gradual. A squircle uses a superellipse to achieve that transition.

**Optical centring.** Start with the icon centred by its bounds, then check how it looks at its displayed size. A right-pointing play triangle can look left-heavy because most of its area sits near its base. A small shift to the right can make it look centred while the button stays aligned to the grid.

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

- Use one set of line icons on a 16 px grid. Default to 16 px in the app UI and keep the stroke at 1.5 px across sizes. The choice of set is recorded in the [ADR-011 notes](../architecture/adr/ADR-011-design-system.md) after a licence and coverage check.
- Icon-only buttons have a tooltip.

## Motion

- Motion exists for **continuity** (where did this panel come from?) and **feedback**, never decoration.
- Durations: `--duration-interaction` (120 ms) for state changes; at most 200 ms for panels.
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

| Data        | Format                                                                  |
| ----------- | ----------------------------------------------------------------------- |
| Exit status | "exit 1"; signals by name, for example "SIGINT"                         |
| Paths       | Monospace; `~` for the home folder in compact views                     |
| Counts      | Thousands separators for the current locale, for example "12,480 lines" |

## Open questions

- Which icon set: GNOME's symbolic icons for native consistency, or a general set such as Lucide (ISC licence) for coverage?
