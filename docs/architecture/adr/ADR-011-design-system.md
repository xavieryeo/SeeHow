# ADR-011 design system implementation notes

This records the DEV-003 component and styling choice for [ADR-011](https://github.com/xavieryeo/SeeHow/issues/165). The terminal layout decision remains in the parent issue.

## Component and styling choice

Use React composition, native HTML controls and one semantic CSS token set. A token names a purpose, such as the surface behind text or the outline for keyboard focus. Components consume the purpose, and the root theme supplies its value. The same component markup therefore works in both themes. React owns the selected theme and derives the document theme from the system when requested. CSS handles reduced motion independently so it follows the system in every theme.

The theme dropdown uses a native select. The title bar reuses its disclosure and native modal dialog from DEV-002. These primitives provide platform interaction and browser-managed modality. Tabs supply their own roving focus and selected panel because HTML has no native tab control. A headless library such as Radix Primitives would supply tabs and overlays with more edge-case handling, at the cost of new dependencies and a larger component API. The small current component set uses the browser and existing React dependencies.

## Accent

- **Accent.** The logo salmon, `#FA8072`, is the accent fill in both themes, with dark text `#2B1410` on it (6.94:1); white text would reach only 2.5:1. On the Light surfaces salmon reaches only 2.1–2.5:1, so Light uses `--accent-strong` (`#B8473B`, 4.85:1 on the canvas) for accent-coloured borders and text, such as a checked switch's outline. In Dark, salmon already reaches 5.1–7.3:1, so `--accent-strong` is the same salmon.
- **Error in Dark.** `--error` is `#FF79C6`, a pink-magenta 40° of hue from the salmon accent, with `#33091F` text on it (7.34:1). The earlier `#FF9BB0` was only 19° from salmon at the same lightness, so errors and primary actions looked alike. Errors still pair colour with an icon or text.

## Component conventions

- Use `Button` for actions and `IconButton` for icon-only actions with an explicit accessible name. Use native disabled behavior when an action is unavailable. For an in-progress action, supply a visible busy label and set `loading` to expose `aria-busy` and prevent repeat activation. Keep completion status in a separate live region when an async operation needs an announcement.
- Give each text field a visible label. Provide a specific correction through `error` to connect the message with the field and expose its invalid state. Pair a switch with a stable visible label so its checked state carries the on/off meaning.
- Keep tooltip text supplementary. It appears on focus or hover and Escape dismisses it. Keep essential instructions visible.
- Use a labelled native modal dialog with a clear initial focus and a visible dismissal action. Escape dismisses the modal and focus returns to the trigger. The title-bar disclosure supports F10, Tab and Escape.
- Tabs use Arrow Left and Arrow Right to move and select, Home and End to jump, and Tab to leave the active tab. Use short, distinct tab labels and content that can be displayed immediately.

## Walkthrough for DEV-003

[Implementation issue #225](https://github.com/xavieryeo/SeeHow/issues/225). Related requirements are [FR-U08](https://github.com/xavieryeo/SeeHow/issues/105), [FR-U10](https://github.com/xavieryeo/SeeHow/issues/107) and [FR-U07](https://github.com/xavieryeo/SeeHow/issues/104).

- `frontend/src/App.tsx` owns the theme picker and gates the showcase to development. `theme.ts` applies Light or Dark on the root and subscribes to system changes while System is selected. Theme choices reset on reload.
- `frontend/src/styles.css` defines the theme values and shared control styles. `controls.tsx` provides button, field, switch, tooltip and tab behavior. `Showcase.tsx` demonstrates their composition and validation.
- `frontend/src/WindowBar.tsx` uses the shared buttons and tokens. Tauri commands, permissions and production CSP are unchanged. If system preference detection is unavailable, System resolves to Light. A denied title-bar action still surfaces the existing error message.

### Verification

- `pnpm run check` passed formatting, lint, type checking, 11 component tests and 7 security checks. `pnpm run build` built the production frontend.
- **Acceptance evidence: Ubuntu 26.04 LTS (x86-64), release executable, WebKitGTK under headless Mutter ([ADR-014](ADR-014-platform-support.md)).** The smoke test opens the menu with F10, moves with Tab and Shift+Tab, opens About with Enter, closes it with Escape and checks that focus returns to Menu. It checks that keyboard focus draws an outline at least 2px wide with 3:1 contrast. It selects Light and Dark, checks that the canvas, title bar and welcome card repaint, and measures every visible text pair on the welcome screen and title bar against 4.5:1 and the theme selector's border against 3:1. It then returns to System. The CI log prints the lowest measured values. Computed from the token values, they are 6.94:1 for text (dark text on the salmon accent, both themes) and 4.00:1 for the border (Light).
- **Not yet verified in WebKitGTK.** The tabs, tooltip, switch and text field appear only in the development showcase, which the release build omits. The jsdom component tests cover their behaviour. Reduced motion is not exercised, because the smoke test runs with default GNOME settings.
- **Historical, not acceptance evidence.** With `pnpm run dev`, headless Chromium on Debian 13 exercised the same keyboard paths, the showcase tabs, tooltip dismissal and reduced motion, with a Tauri stub rendering the title bar. Its reported lowest text contrast, 7.60:1, is above the 7.21:1 computed from the tokens of that time, so that run missed at least one pair. The [Light](../evidence/dev-003-light.png) and [Dark](../evidence/dev-003-dark.png) screenshots come from that run.

### Review questions

1. Do these semantic color roles cover the title bar, welcome screen and controls without per-theme component overrides?
2. Does the native theme dropdown behave consistently in the target WebKitGTK session?
3. Does focus return to the expected trigger after both Enter/Done and Escape in each dialog?
4. Are disabled, loading and invalid states clear when encountered by keyboard?
