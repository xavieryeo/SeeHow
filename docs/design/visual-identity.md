# Visual identity

## Name

- Write **SeeHow**: one word, with a capital S and H.
- Use `seehow` for the binary and package names.

### Application ID

The application ID is `io.github.xavieryeo.SeeHow`. Linux desktop entries, AppStream metadata, icon file names and D-Bus names derive from it, so the desktop entry is `io.github.xavieryeo.SeeHow.desktop`. Tauri also derives the app's data and config directories from it, so it does not change once settings persistence or packaging lands.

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

Needed before packaging. Check the current GNOME app icon guidelines when drawing.

| Asset              | Format and location                                          | Used by                         |
| ------------------ | ------------------------------------------------------------ | ------------------------------- |
| Master             | SVG on a 128×128 grid, kept in the repo                      | Source of every export          |
| App icon           | SVG, `hicolor/scalable/apps/<app-id>.svg`                    | Launcher, dock, window switcher |
| Symbolic icon      | SVG, `hicolor/symbolic/apps/<app-id>-symbolic.svg`           | Small sizes, panels             |
| Raster exports     | PNG at 32, 64, 128, 256 and 512 px, plus 2× where Tauri asks | Tauri bundler, README           |
| AppStream metainfo | XML with a summary and screenshots in both themes            | Software centres                |

## Colour

- The **brand accent** is the logo salmon, `#FA8072`: the `--accent` token in both themes. On light surfaces, accent-coloured text and borders use `--accent-strong` (`#B8473B`).
- Brand colour and semantic colour are separate. The accent never means success, safety or a particular authority; those have their own roles in the [design language](design-language.md#colour-roles).
- The neutrals are `--canvas`, `--surface`, `--raised`, `--text`, `--muted` and `--border` ([design system](design-system.md)).
- The terminal's ANSI palette is not brand colour. It serves readability of program output ([design system](design-system.md#terminal-theming)).

## Typography

- **UI:** the system UI font (`system-ui`, Ubuntu Sans on a default Ubuntu desktop). It keeps the app native and follows the user's settings.
- **Literal data and terminal:** GNOME's monospace font by default. Users can choose other fonts; Nerd Fonts are recommended, in their Mono variant for the terminal.
- **Wordmark:** "SeeHow" in the UI font, bold, tracking −0.04em, as on the welcome screen. **Proposed:** also keep an outlined SVG of the wordmark for documents and any website, so it does not depend on installed fonts.

## Tagline

**Proposed:** "See what ran, what changed, and what it was allowed to do." ([Creative direction](creative-direction.md#north-star)). The current code uses "A terminal-first engineering workbench" as an interim line. Replace the interim line once this tagline is accepted.

## Imagery and screenshots

- Show the real UI only; never present mock-ups as the product.
- Use the default window size (900×620), both themes, and the target environment (Ubuntu 26.04 LTS, WebKitGTK).
- Label fixture data as fixture data.
- No stock imagery or illustrations of hackers, locks or robots.
