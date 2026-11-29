# Visual identity

## Name

- Write **SeeHow**: one word, with a capital S and H.
- Use `seehow` for the binary and package names.

### Application ID

The application ID is `io.github.xavieryeo.SeeHow`. Linux desktop entries, AppStream metadata, icon file names and D-Bus names derive from it, so the desktop entry is `io.github.xavieryeo.SeeHow.desktop`. Tauri also derives the app's data and config directories from it, so it never changes.

## Logomark

- **Keep the prompt glyph `>_O`.** It says "terminal first" and already appears in the app.
- **Construction.** The [product logo guide](product-logo.md) gives the source SVG, its grid, strokes and export steps.
- **Colour.** Accent on a neutral background. No gradients, glow or texture.
- **Minimum size:** 16 px.
- **Don't** rotate it, add effects, recolour it outside the palette, place it on busy images or replace the glyph.

## Colour

- The **brand accent** is the logo salmon, `#FA8072`: the `--accent` token in both themes. On light surfaces, accent-coloured text and borders use `--accent-strong` (`#B8473B`).
- Brand colour and semantic colour are separate. The accent never means success, safety or a particular authority; those have their own roles in the [design language](design-language.md#colour-roles).
- The neutrals are `--canvas`, `--surface`, `--raised`, `--text`, `--muted` and `--border` ([design system](design-system.md)).
- The terminal's ANSI palette is not brand colour. It serves readability of program output ([design system](design-system.md#terminal-theming)).

## Typography

- **UI:** the system UI font (`system-ui`, Ubuntu Sans on a default Ubuntu desktop). It keeps the app native and follows the user's settings.
- **Literal data and terminal:** Monospace font.
- **Wordmark:** "SeeHow" in the UI font, bold, tracking −0.04em.
