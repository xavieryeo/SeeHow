# ADR-011 — Terminal-first desktop component architecture

**Decision for M0, 2026-11-30.** Give the active terminal the main workspace. Put command details and change review within reach through optional views. M0 delivers the window and shared controls. The workspace described here guides the later terminal and review implementations. [Decision issue #165](https://github.com/xavieryeo/SeeHow/issues/165) · [Terminal-first product direction](https://github.com/xavieryeo/SeeHow/issues/233)

## Workspace and focus

A tab contains one pane or a split of panes. Each terminal pane references a session by stable ID. The workspace remembers the active pane in each tab. Returning to a tab restores that pane, and terminal input goes only to the focused terminal. Moving focus, resizing a split or opening an inspector leaves the shell running. The headless runtime owns the session lifetime and reports exit or disconnect to every attached view. [Tabs, panes and session navigation](https://github.com/xavieryeo/SeeHow/issues/102)

The status bar follows the active pane. Its segments identify the workspace or session, working directory when known, profile and actual readiness. Switching panes replaces those values together. An unavailable value is omitted or labelled unknown. A requested profile and shell-reported directory cannot establish that isolation is active. Only the enforcement backend can confirm that state. [Contextual status and layout](https://github.com/xavieryeo/SeeHow/issues/226) · [Security status invariant](https://github.com/xavieryeo/SeeHow/issues/154)

The inspector starts closed. Open it for a selected session, command or change, resize it by pointer or keyboard, and dismiss it to return focus to the control or pane that opened it. While the inspector has focus, its keystrokes stay in the inspector.

## Renderer, command records and change review

- **Terminal renderer.** Feed the standalone renderer ordered terminal bytes and viewport dimensions. A recorded stream can drive it without a live shell, workspace or inspector. In a live session, input and resize requests use the session-scoped runtime interface. A busy shell can then update its own screen independently of React layout updates. [Renderer fixtures and engine decision](https://github.com/xavieryeo/SeeHow/issues/295) · [Live PTY integration](https://github.com/xavieryeo/SeeHow/issues/296)
- **Command records.** The VT stream drives the screen, including full-screen programs. An independent index associates observed command boundaries with session and command IDs for inspection and copying. If shell hooks are missing or boundaries are uncertain, ordinary rendering and text selection still work. ADR-021 owns the details of wrapping, truncation, alternate-screen records and export. [ADR-021 #238](https://github.com/xavieryeo/SeeHow/issues/238) · [Command selection](https://github.com/xavieryeo/SeeHow/issues/231)
- **Change review.** A standalone source/diff view takes a file and revision pair or a change set. It can open from an inspector or directly from the workspace without a terminal selection. Show the evidence for attribution and label uncertainty. Applying or reversing a change requires explicit approval and a backend conflict check. [Source and diff review](https://github.com/xavieryeo/SeeHow/issues/111)

Terminal output, escape sequences and shell hooks are untrusted data. A writable native PTY carries the user's shell authority. The WebView sends typed, session-scoped requests through narrow IPC. The runtime validates the target and permitted operation, and restricted sessions require verified broker enforcement. If it is unavailable, the operation fails closed. [Desktop host boundary](ADR-001-desktop-shell.md) · [Session trust boundaries](https://github.com/xavieryeo/SeeHow/issues/63)

## Alternatives and verification

A docking framework would allow arbitrary panel arrangements, at the cost of more focus, sizing and restoration behavior to test. Start with tabs, splits and one optional inspector. Rendering the terminal as a list of command cards would simplify block selection but lose cursor-addressed screen updates as soon as a full-screen program starts. Keeping the screen and index independent preserves both interactions.

The M0 WebKitGTK tests exercised native window controls, theme changes and keyboard focus. The security checks verified the five window permissions and the production content policy. [Window controls PR](https://github.com/xavieryeo/SeeHow/pull/312) · [Design system PR](https://github.com/xavieryeo/SeeHow/pull/314) · [Desktop CI evidence](https://github.com/xavieryeo/SeeHow/actions/runs/46389608687)

For layout acceptance, switch between sessions with different states, resize by keyboard, dismiss the inspector and confirm input returns to the intended pane. Test the renderer with a full-screen fixture that has no shell hooks. Open a diff with no live terminal, edit the file independently, and verify that attempting to reverse the reviewed change preserves the intervening edit. Docking, layout persistence, terminal conformance and change-review implementation remain later work.

## Component and styling choice

Use React composition, native HTML controls and one semantic CSS token set. A token names a purpose, such as the surface behind text or the outline for keyboard focus. Components consume the purpose, and the root theme supplies its value. The same component markup therefore works in both themes. React owns the selected theme and derives the document theme from the system when requested. CSS handles reduced motion independently so it follows the system in every theme.

The theme dropdown uses a native select. The title bar reuses its disclosure and native modal dialog from DEV-002. These primitives provide platform interaction and browser-managed modality. Tabs supply their own roving focus and selected panel because HTML has no native tab control.

The [Ant Design visual guide](../../design/design.md) sets the type scale, control dimensions, button hierarchy and tab indicator. Static CSS implements these rules under the desktop content policy. Floating UI React (MIT) positions the supplementary tooltip, handles hover and keyboard dismissal, and adjusts placement at viewport edges. Adding the full Ant Design component package would also supply these controls and require integrating its theme and style delivery with the WebView. The native select, dialog and disclosure already supply the platform interactions this increment needs.

The welcome screen, About dialog and favicon share the same [SeeHow SVG](../../design/seehow.svg). Vite serves the imported SVG in development and emits it as a local file in release builds so the production image policy can load it.

## Accent

- **Accent.** The logo salmon, `#FA8072`, is the accent fill in both themes, with dark text `#2B1410` on it (6.94:1); white text would reach only 2.5:1. On the Light surfaces salmon reaches only 2.1–2.5:1, so Light uses `--accent-strong` (`#B8473B`, 4.85:1 on the canvas) for accent-coloured borders and text, such as a checked switch's outline. In Dark, salmon already reaches 5.1–7.3:1, so `--accent-strong` is the same salmon.
- **Error in Dark.** `--error` is `#FF79C6`, a pink-magenta 40° of hue from the salmon accent, with `#33091F` text on it (7.34:1). The earlier `#FF9BB0` was only 19° from salmon at the same lightness, so errors and primary actions looked alike. Errors still pair colour with an icon or text.

## Component conventions

- Use `Button variant="primary"` for the main action in a decision and the default outlined `Button` for secondary actions. Use `Button` for text actions and `IconButton` for icon-only actions with an explicit accessible name. Use native disabled behavior when an action is unavailable. For an in-progress action, supply a visible busy label and set `loading` to expose `aria-busy` and prevent repeat activation. Keep completion status in a separate live region when an async operation needs an announcement.
- Give each text field a visible label. Provide a specific correction through `error` to connect the message with the field and expose its invalid state. Pair a switch with a stable visible label so its checked state carries the on/off meaning.
- Keep tooltip text supplementary. It appears on focus or hover and Escape dismisses it. Keep essential instructions visible.
- Use a labelled native modal dialog with a clear initial focus and a visible dismissal action. Escape dismisses the modal and focus returns to the trigger. The title-bar disclosure supports F10, Tab and Escape. An underline identifies keyboard focus on Menu. Hovering or opening the menu shades its trigger.
- Tabs use Arrow Left and Arrow Right to move and select, Home and End to jump, and Tab to leave the active tab. Use short, distinct tab labels and content that can be displayed immediately.

## Walkthrough for DEV-003

[Implementation issue #225](https://github.com/xavieryeo/SeeHow/issues/225). Related requirements are [FR-U08](https://github.com/xavieryeo/SeeHow/issues/105), [FR-U10](https://github.com/xavieryeo/SeeHow/issues/107) and [FR-U07](https://github.com/xavieryeo/SeeHow/issues/104).

- The app and the standalone showcase share `frontend/src/ThemePicker.tsx`. `theme.ts` applies Light or Dark on the root and subscribes to system changes while System is selected. Theme choices reset on reload.
- `frontend/src/styles.css` defines the theme values and shared control styles. `controls.tsx` provides button, field, switch, tooltip and tab behavior. The development page at `/tests/showcase.html` renders `frontend/tests/Showcase.tsx` to demonstrate their composition and validation.
- `frontend/src/WindowBar.tsx` uses the shared buttons and tokens. Tauri commands, permissions and production CSP are unchanged. If system preference detection is unavailable, System resolves to Light. A denied title-bar action still surfaces the existing error message.

### Verification

Run `pnpm run check` for the component and security regression tests and `pnpm run build` to type-check and bundle the production frontend. Follow the [desktop test steps](../../../README.md#run-the-tests) on Ubuntu 26.04 LTS x86-64.

- The release smoke test checks the packaged artwork, title-bar keyboard focus, dialog dismissal and focus restoration. In Light and Dark it measures visible text contrast (4.5:1 minimum), the selector border and keyboard focus outline (3:1 minimum), checks the repaint, and saves screenshots to the CI artifact `desktop-smoke-screenshot`.
- The development showcase runs in WebKitGTK MiniBrowser on the same Wayland display. It checks field validation, the switch, keyboard tab selection, the selected underline, button sizing and hierarchy, tooltip placement and Escape dismissal, and the system reduced-motion preference.

The Ubuntu run measured a minimum text contrast of 6.94:1 in both themes, a selector border contrast of 4.00:1 in Light and 5.79:1 in Dark, and a 2 px keyboard outline at 8.77:1. [Desktop CI run](https://github.com/xavieryeo/SeeHow/actions/runs/46389608687) · [Light screenshot](../evidence/dev-003-light.png) · [Dark screenshot](../evidence/dev-003-dark.png)

### Review questions

1. Do these semantic color roles cover the title bar, welcome screen and controls without per-theme component overrides?
2. Does the native theme dropdown behave consistently in the target WebKitGTK session?
3. Does focus return to the expected trigger after both Enter/Done and Escape in each dialog?
4. Are disabled, loading and invalid states clear when encountered by keyboard?
