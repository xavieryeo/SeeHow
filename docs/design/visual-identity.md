# Visual identity

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** owner sign-off
- **Builds on:** [Creative direction](creative-direction.md), [Brand aesthetics](brand-aesthetics.md)

## What this is

Visual identity is the set of concrete, recognisable elements and the rules for using them: the name, logomark, wordmark, app icon, brand colour, typography and imagery. Aesthetics describe qualities; identity is the assets that carry them. It is a small subset of the UI, but it is what people remember and what appears outside the app: launcher, dock, software centre, README.

## Current state

| Element  | Today                                                                        | Gap                                                         |
| -------- | ---------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Name     | "lets-see", lowercase, in the title bar and welcome heading                  | Usage rules not written                                     |
| Mark     | `>_` prompt in a rounded square, accent on a raised surface (welcome screen) | No vector master                                            |
| App icon | `src-tauri/icons/icon.png`, 32×32 PNG of the same motif                      | No scalable or symbolic icon; too small for packaging       |
| Accent   | `--accent`: #234c90 light, #a8c7ff dark ([PR #314])                          | Brand and semantic colour not separated in writing          |
| Wordmark | System UI sans, bold, tracking −0.04em                                       | Depends on installed fonts                                  |
| Tagline  | Interim: "A terminal-first engineering workbench" ([PR #314])                | No tagline chosen yet                                       |
| App ID   | Tauri identifier `dev.lets-see.desktop`                                      | See below: decide before packaging and settings persistence |

## Name

- Write **lets-see**: lowercase, with a hyphen and no apostrophe, including at the start of a sentence in the UI.
- It reads as "let's see": the product is about seeing what happened.
- Use `lets-see` for the binary and package names.

### Application ID: decide soon

Linux desktop entries, AppStream metadata, icon file names and D-Bus names are conventionally derived from a reverse-DNS application ID. The current Tauri identifier, `dev.lets-see.desktop`, has two problems:

- with the `.desktop` suffix, the desktop entry would conventionally be named `dev.lets-see.desktop.desktop`;
- the D-Bus specification discourages hyphens in bus names.

Tauri also derives the app's data and config directories from this identifier, so changing it after DEV-005 settings persistence [#227] or DEV-007 packaging [#229] would strand existing settings. **Proposed:** choose an ID based on a domain the project controls, without hyphens or a `.desktop` suffix (for example `<reverse-domain>.LetsSee`), before either of those lands.

## Logomark

- **Keep the prompt glyph `>_`.** It says "terminal first" and already appears in the app.
- **Construction.** Draw it as vector shapes, not as a font glyph, on a 128×128 grid. The chevron and underscore share one stroke weight. The container is a rounded square on GNOME's app icon grid.
- **Colour.** Accent on a neutral background. No gradients, glow or texture.
- **Variants:**
  - full-colour app icon;
  - symbolic icon: monochrome, 16×16 grid, for panels and notifications;
  - single-colour mark for documents.
- **Clear space:** at least a quarter of the mark's width on every side.
- **Minimum size:** 16 px. Use the symbolic variant below 32 px.
- **Don't** rotate it, add effects, recolour it outside the palette, place it on busy images or replace the glyph.

## App icon deliverables

Needed before DEV-007 packaging [#229]. Check the current GNOME app icon guidelines when drawing.

| Asset              | Format and location                                          | Used by                         |
| ------------------ | ------------------------------------------------------------ | ------------------------------- |
| Master             | SVG on a 128×128 grid, kept in the repo                      | Source of every export          |
| App icon           | SVG, `hicolor/scalable/apps/<app-id>.svg`                    | Launcher, dock, window switcher |
| Symbolic icon      | SVG, `hicolor/symbolic/apps/<app-id>-symbolic.svg`           | Small sizes, panels             |
| Raster exports     | PNG at 32, 64, 128, 256 and 512 px, plus 2× where Tauri asks | Tauri bundler, README           |
| AppStream metainfo | XML with a summary and screenshots in both themes            | Software centres                |

## Colour

- The **brand accent** is the `--accent` token in each theme.
- Brand colour and semantic colour are separate. The accent never means success, safety or a particular authority; those have their own roles in the [design language](design-language.md#colour-roles).
- The neutrals are `--canvas`, `--surface`, `--raised`, `--text`, `--muted` and `--border` ([design system](design-system.md)).
- The terminal's ANSI palette is not brand colour. It serves readability of program output ([design system](design-system.md#terminal-theming)).

## Typography

- **UI:** the system UI font (`system-ui`, Ubuntu Sans on a default Ubuntu desktop). It keeps the app native and follows the user's settings.
- **Literal data and terminal:** the user's monospace font. The terminal default follows GNOME's monospace font setting.
- **Wordmark:** "lets-see" in the UI font, bold, tracking −0.04em, as on the welcome screen. **Proposed:** also keep an outlined SVG of the wordmark for documents and any website, so it does not depend on installed fonts.

## Tagline

**Proposed:** "See what ran, what changed, and what it was allowed to do." ([Creative direction](creative-direction.md#north-star)). [PR #314] replaces the agent-era line with ADR-016's description as an interim. Replace the interim line once this tagline is accepted.

## Imagery and screenshots

- Show the real UI only; never present mock-ups as the product.
- Use the default window size (900×620), both themes, and the target environment (Ubuntu 26.04 LTS, WebKitGTK) [#168].
- Label fixture data as fixture data.
- No stock imagery or illustrations of hackers, locks or robots.

[#168]: https://github.com/xavieryeo/lets-see/issues/168
[#227]: https://github.com/xavieryeo/lets-see/issues/227
[#229]: https://github.com/xavieryeo/lets-see/issues/229
[#233]: https://github.com/xavieryeo/lets-see/issues/233
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
