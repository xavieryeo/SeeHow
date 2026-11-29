# Design system

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review; changes ship with the code that uses them
- **Implements:** [Design language](design-language.md)
- **Decision record:** [Design-system implementation notes](../architecture/adr/ADR-011-design-system.md)

## What this is

The design system is the implementation of the design language: tokens, components, patterns, their documentation and the rules for changing them. SeeHow builds it from React, native HTML controls and CSS custom properties, without a component library.

The design language says what the parts mean. The design system is how those meanings become reusable, testable code.

## Current state

- **27 tokens:**
  - fonts (2), small text size, spacing (5), radii (2), border width, overlay elevation, interaction duration, scrim;
  - 13 themed colours: `canvas`, `surface`, `raised`, `text`, `muted`, `border`, `accent`, `on-accent`, `accent-hover`, `accent-strong`, `focus`, `error`, `on-error`.
- **Themes:** Light, Dark and System, set through `data-theme` on the root element. Reduced motion sets `--duration-interaction` to 0. The switch supports forced colours.
- **Controls:** `Button`, `IconButton`, labelled text field with error, switch, tooltip, tabs with roving focus, native select, native modal dialog, and the disclosure menu.
- **Evidence:** a development-only showcase and 11 component tests. Contrast measured in WebKitGTK on Ubuntu 26.04: lowest 6.94:1 for text (dark text on the salmon accent) and 4.00:1 for borders across both themes.

## Architecture

- **Two layers for now:** semantic tokens with literal values per theme, consumed by component styles. Add a primitive palette layer only when several semantic tokens need to share values.
- **Naming:**
  - `--<role>` for a role, with its paired foreground as `--on-<role>`;
  - state variants as suffixes: `-hover`, `-active`;
  - sizes from `xs` to `xl`.
- **Themes:** `:root` defines Light; `:root[data-theme="dark"]` overrides colour roles only. System follows `prefers-color-scheme` as WebKitGTK reports it.
- **Rule:** components use semantic tokens only. No raw colours, font families or durations outside the token definitions ([guardrail G-05](design-guardrails.md)).

## Proposed token additions

Add each token when the first feature needs it, with a contrast check in both themes ([G-04](design-guardrails.md)).

| Tokens                                                               | Purpose                          | First needed                      |
| -------------------------------------------------------------------- | -------------------------------- | --------------------------------- |
| `--success`, `--on-success`                                          | Quiet success                    | Command status, M2                |
| `--warning`, `--on-warning`                                          | Needs attention                  | Disconnected sessions, M1         |
| `--info`                                                             | Reported metadata                | Provenance tags, M2               |
| `--selection`, `--on-selection`                                      | Selected rows and command blocks | M2                                |
| `--authority-native`, `-restricted`, `-agent`, `-remote`             | Authority badges                 | Native at M1; the others at M4–M5 |
| `--diff-add`, `--diff-remove`, `--diff-change` (with `-bg` variants) | Diffs                            | M6                                |
| `--duration-panel`                                                   | Opening and closing panels       | M3                                |
| `--z-overlay`, `--z-tooltip`                                         | Stacking order                   | M1                                |
| `--target-min`                                                       | Minimum pointer target (24px)    | M1                                |

## Terminal theming

Terminal colours are a separate set, because they serve programs rather than the app's chrome.

- **Layers:**
  - app chrome follows this design system and GNOME conventions, and meets [G-04](design-guardrails.md) in every theme;
  - the terminal palette is the user's choice;
  - 256-colour and 24-bit output render exactly as sent. Only the 16 ANSI colours, foreground, background, cursor and selection are themed.
- **Tokens:** `--term-fg`, `--term-bg`, `--term-cursor`, `--term-cursor-text`, `--term-selection` and `--term-ansi-0` to `--term-ansi-15`.
- **Default palettes:** one per app theme.
  - Default foreground on background at least 7:1.
  - ANSI colours 0, 7, 8 and 15 are close to the background or foreground by design.
  - The others, used as text on the default background, reach 4.5:1.
- **User schemes:**
  - any scheme is allowed, including ones below these targets, such as Gruvbox or Dracula;
  - the scheme picker shows each colour's contrast against the scheme's background and flags those below 4.5:1;
  - schemes are stored as light and dark pairs and follow the app's System, Light or Dark setting. A scheme without a variant for the current mode uses the default palette, unless the user pins it.
- **Chrome with a user scheme:** pinning a scheme variant sets the chrome to the matching app theme. The session tab strip may take the terminal background. Text, accent, status and authority colours stay on app tokens.
- **High contrast:** when GNOME's high-contrast setting is on, use a high-contrast palette and minimum contrast. Users can also turn minimum contrast on. Otherwise it is off, because it changes what programs drew. Whether the engine provides it is decided with the terminal engine choice.
- **Translucency:** none by default. Background opacity is a user setting for the terminal background only: no blur, never behind chrome text, and off while high contrast is on.
- **Meaning:** terminal colours never carry app meaning. A red line of output is the program's choice, not an app error. A scheme cannot change how authority or status looks.

## Components

| Component                                                      | Status  | Milestone         |
| -------------------------------------------------------------- | ------- | ----------------- |
| Button, IconButton                                             | Built   | M0                |
| Text field with error                                          | Built   | M0                |
| Switch                                                         | Built   | M0                |
| Select (native)                                                | Built   | M0                |
| Tooltip (supplementary text only)                              | Built   | M0                |
| Tabs within a view                                             | Built   | M0                |
| Dialog (native modal), disclosure menu, window bar             | Built   | M0                |
| Terminal pane                                                  | Planned | M1                |
| Tab strip for sessions and places (distinct from in-view tabs) | Planned | M1, M3            |
| Status bar and segments (Powerline style, truthful)            | Planned | M1 basic, M3 full |
| Authority badge                                                | Planned | M1 (native)       |
| Status label, provenance tag                                   | Planned | M1, M2            |
| Toast, confirmation dialog pattern                             | Planned | M1                |
| Pane splitter (keyboard-resizable)                             | Planned | M3                |
| Command palette                                                | Planned | M3                |
| Command-block gutter, checkbox, clipboard preview              | Planned | M2                |
| Inspector panel                                                | Planned | M4                |
| File tree, editor surface, diff and merge view, commit graph   | Planned | M6                |
| Graph canvas (verified and inferred edges)                     | Planned | M7, M8            |

## Component contract

Every shared component documents, demonstrates in the showcase and tests:

- **Purpose and anatomy:** what it is for and its parts.
- **States:** default, hover, active, focus-visible, disabled, loading, error and selected, where they apply.
- **Keyboard:** keys and focus behaviour, following the [design-system implementation notes](../architecture/adr/ADR-011-design-system.md).
- **Accessibility:** role, accessible name and description, live-region use.
- **Theming:** correct in Light, Dark and forced colours where WebKitGTK supports them.
- **Motion:** honours reduced motion.
- **Size limits:** minimum and maximum, and behaviour at the minimum window size (420×380).
- **Coverage:** a [visual regression](visual-regression-testing.md) case for each state.

## Patterns

- **Settings** apply immediately, as in GNOME apps. Destructive changes ask first.
- **Forms:** label above the field, specific error below it, focus moved to the first error.
- **Confirmation** only for irreversible or authority-changing actions. The buttons name the action.
- **Empty states** say what belongs here and offer the one action that fills it.
- **Errors** appear next to their cause. Use a global message only when there is no specific place.
- **Loading** says what is loading. Never show an indefinite spinner for a long process.
- **Notifications:**
  - in-app toasts for results;
  - system notifications only when the window is unfocused and the user enabled them, for example when a long command finishes.

## Governance

- **Promote a component** to the shared set when a second feature needs it; until then keep it local to its feature.
- **New UI dependencies** (headless primitives such as Radix, an icon set or a font) need a note in the [design-system implementation notes](../architecture/adr/ADR-011-design-system.md) and a licence check ([G-18](design-guardrails.md)).
- **Token changes** include contrast results and updated visual baselines in the same pull request.
- **The showcase** lists every shared component in every state, and visual regression tests cover it.
- **Deprecation:** mark it in code, open a removal issue, and remove it within one milestone.
