# Design system

## What this is

The design system is the implementation of the [design language](design-language.md): tokens, components, patterns, their documentation and the rules for changing them. SeeHow builds it from React, native HTML controls and CSS custom properties, without a component library. Implementation decisions are recorded in the [design-system implementation notes](../architecture/adr/ADR-011-design-system.md).

The design language says what the parts mean. The design system is how those meanings become reusable, testable code.

## Tokens

- **Type and layout:** `--font-ui`, `--font-mono`, `--text-small`, `--space-xs` to `--space-xl`, `--radius-control`, `--radius-panel`, `--border-width`, `--target-min` (24px).
- **Depth and motion:** `--elevation-overlay`, `--scrim`, `--z-overlay`, `--z-tooltip`, `--duration-interaction`.
- **Themed colours:** `--canvas`, `--surface`, `--raised`, `--text`, `--muted`, `--border`, `--accent`, `--on-accent`, `--accent-hover`, `--accent-strong`, `--focus`, `--error`, `--on-error`, `--warning`, `--on-warning`, `--authority-native`.
- **Terminal colours:** see [terminal theming](#terminal-theming).

Every token pair meets [G-04](design-guardrails.md) in both themes, measured in WebKitGTK on Ubuntu 26.04 LTS.

## Themes

Light, Dark and System, set through `data-theme` on the root element. Reduced motion sets `--duration-interaction` to 0. The switch supports forced colours.

## Architecture

- **Two layers:** semantic tokens with literal values per theme, consumed by component styles. Add a primitive palette layer only when several semantic tokens need to share values.
- **Naming:**
  - `--<role>` for a role, with its paired foreground as `--on-<role>`;
  - state variants as suffixes: `-hover`, `-active`;
  - sizes from `xs` to `xl`.
- **Themes:** `:root` defines Light; `:root[data-theme="dark"]` overrides colour roles only. System follows `prefers-color-scheme` as WebKitGTK reports it.
- **Rule:** components use semantic tokens only. No raw colours, font families or durations outside the token definitions ([guardrail G-05](design-guardrails.md)).
- **New tokens** come with a contrast check in both themes ([G-04](design-guardrails.md)).

## Terminal theming

Terminal colours are a separate set, because they serve programs rather than the app UI.

- **Layers:**
  - the app UI follows this design system and GNOME conventions, and meets [G-04](design-guardrails.md) in every theme;
  - the terminal has its own palette;
  - 256-colour and 24-bit output render exactly as sent. Only the 16 ANSI colours, foreground, background, cursor and selection are themed.
- **Tokens:** `--term-fg`, `--term-bg`, `--term-cursor`, `--term-cursor-text`, `--term-selection` and `--term-ansi-0` to `--term-ansi-15`.
- **Default palettes:** one per app theme.
  - Default foreground on background at least 7:1.
  - ANSI colours 0, 7, 8 and 15 are close to the background or foreground by design.
  - The others, used as text on the default background, reach 4.5:1.
- **High contrast:** when GNOME's high-contrast setting is on, the terminal uses a high-contrast palette and minimum contrast. Otherwise minimum contrast is off, because it changes what programs drew.
- **Translucency:** none.
- **Meaning:** terminal colours never carry app meaning. A red line of output is the program's choice, not an app error. The terminal palette cannot change how authority or status looks.

## Components

- `Button`, `IconButton`
- Text field with error
- Switch
- Select (native)
- Tooltip (supplementary text only)
- Tabs within a view
- Dialog (native modal), disclosure menu, window bar
- Terminal pane
- Session tab strip (distinct from tabs within a view)
- Status bar and segments (Powerline style, truthful)
- Authority badge
- Status label, provenance tag
- Toast, confirmation dialog

## Component contract

Every shared component documents, demonstrates in the showcase and tests:

- **Purpose and anatomy:** what it is for and its parts.
- **States:** default, hover, active, focus-visible, disabled, loading, error and selected, where they apply.
- **Keyboard:** keys and focus behaviour, following the [design-system implementation notes](../architecture/adr/ADR-011-design-system.md).
- **Accessibility:** role, accessible name and description, live-region use.
- **Theming:** correct in Light, Dark and forced colours where WebKitGTK supports them.
- **Motion:** honours reduced motion.
- **Size limits:** minimum and maximum, and behaviour at the minimum window size (420×380).

## Patterns

- **Confirmation** only for irreversible actions. The buttons name the action.
- **Errors** appear next to their cause. Use a global message only when there is no specific place.
- **Loading** says what is loading. Never show an indefinite spinner for a long process.
- **Notifications** are in-app toasts for results.

## Governance

- **Promote a component** to the shared set when a second feature needs it; until then keep it local to its feature.
- **New UI dependencies** (headless primitives such as Radix, an icon set or a font) need a note in the [design-system implementation notes](../architecture/adr/ADR-011-design-system.md) and a licence check ([G-16](design-guardrails.md)).
- **Token changes** include contrast results and updated visual baselines in the same pull request.
- **The showcase** lists every shared component in every state. It is development-only ([G-09](design-guardrails.md)).
- **Deprecation:** mark it in code, open a removal issue, and remove it within one milestone.
