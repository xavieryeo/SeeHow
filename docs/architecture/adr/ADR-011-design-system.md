# ADR-011 design system implementation notes

This records the DEV-003 component and styling choice for [ADR-011](https://github.com/xavieryeo/lets-see/issues/165). The terminal layout decision remains in the parent issue.

## Component and styling choice

Use React composition, native HTML controls and one semantic CSS token set. A token names a purpose, such as the surface behind text or the outline for keyboard focus. Components consume the purpose, and the root theme supplies its value. The same component markup therefore works in both themes. React owns the selected theme and derives the document theme from the system when requested. CSS handles reduced motion independently so it follows the system in every theme.

The theme dropdown uses a native select. The title bar reuses its disclosure and native modal dialog from DEV-002. These primitives provide platform interaction and browser-managed modality. Tabs supply their own roving focus and selected panel because HTML has no native tab control. A headless library such as Radix Primitives would supply tabs and overlays with more edge-case handling, at the cost of new dependencies and a larger component API. The small current component set uses the browser and existing React dependencies.

## Component conventions

- Use `Button` for actions and `IconButton` for icon-only actions with an explicit accessible name. Use native disabled behavior when an action is unavailable. For an in-progress action, supply a visible busy label and set `loading` to expose `aria-busy` and prevent repeat activation. Keep completion status in a separate live region when an async operation needs an announcement.
- Give each text field a visible label. Provide a specific correction through `error` to connect the message with the field and expose its invalid state. Pair a switch with a stable visible label so its checked state carries the on/off meaning.
- Keep tooltip text supplementary. It appears on focus or hover and Escape dismisses it. Keep essential instructions visible.
- Use a labelled native modal dialog with a clear initial focus and a visible dismissal action. Escape dismisses the modal and focus returns to the trigger. The title-bar disclosure supports F10, Tab and Escape.
- Tabs use Arrow Left and Arrow Right to move and select, Home and End to jump, and Tab to leave the active tab. Use short, distinct tab labels and content that can be displayed immediately.

## Walkthrough for DEV-003

[Implementation issue #225](https://github.com/xavieryeo/lets-see/issues/225). Related requirements are [FR-U08](https://github.com/xavieryeo/lets-see/issues/105), [FR-U10](https://github.com/xavieryeo/lets-see/issues/107) and [FR-U07](https://github.com/xavieryeo/lets-see/issues/104).

- `frontend/src/App.tsx` owns the theme picker and gates the showcase to development. `theme.ts` applies Light or Dark on the root and subscribes to system changes while System is selected. Theme choices reset on reload.
- `frontend/src/styles.css` defines the theme values and shared control styles. `controls.tsx` provides button, field, switch, tooltip and tab behavior. `Showcase.tsx` demonstrates their composition and validation.
- `frontend/src/WindowBar.tsx` uses the shared buttons and tokens. Tauri commands, permissions and production CSP are unchanged. If system preference detection is unavailable, System resolves to Light. A denied title-bar action still surfaces the existing error message.

### Verification

- `pnpm run check` passed formatting, lint, type checking, 11 component tests and 3 security checks. `pnpm run build` built the production frontend.
- With `pnpm run dev`, headless Chromium on Debian 13 exercised the F10 menu, Enter to open, Escape and focus restoration, keyboard tabs, tooltip dismissal, and reduced motion. A Tauri stub rendered the title bar. The Ubuntu 26.04 CI run uses the release executable, WebKitGTK and a headless Mutter Wayland session. Its smoke test selects Light and Dark, checks the rendered backgrounds of the canvas, title bar and welcome card, captures both themes, and returns to System.
- Representative foreground/background pairs met 4.5:1 for text and 3:1 for focus and input borders. The lowest measured values across both themes were 7.60:1 for text and 4.00:1 for the border. [Light screenshot](../evidence/dev-003-light.png) · [Dark screenshot](../evidence/dev-003-dark.png)

### Review questions

1. Do these semantic color roles cover the title bar, welcome screen and controls without per-theme component overrides?
2. Does the native theme dropdown behave consistently in the target WebKitGTK session?
3. Does focus return to the expected trigger after both Enter/Done and Escape in each dialog?
4. Are disabled, loading and invalid states clear when encountered by keyboard?
