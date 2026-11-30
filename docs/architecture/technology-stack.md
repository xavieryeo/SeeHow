# Technology stack: decisions and rationale

Status: **baseline architecture choices**, not proof of implementation. Last reviewed: 2026-11-29.
Related: [ADR-016: terminal-first direction (#233)](https://github.com/xavieryeo/SeeHow/issues/233) · [ADR-001: desktop shell](adr/ADR-001-desktop-shell.md) · [ADR-015: license](adr/ADR-015-project-license.md).

## 1. Decision summary

| Concern | Decision | Status | Main reason |
|---|---|---|---|
| Product interface | **Windowed desktop application, terminal-first** | Selected ([ADR-011](adr/ADR-011-design-system.md)) | Native terminal sessions alongside command records, inspectors, change review and security status |
| Frontend language | **TypeScript** | Selected | Typed application contracts, rapid UI iteration and mature desktop-web tooling |
| Desktop UI | **React** | Selected | Composable stateful interfaces and broad editor, terminal, docking and visualisation ecosystem |
| Desktop host | **Tauri** | Selected ([ADR-001](adr/ADR-001-desktop-shell.md)) | WebKitGTK on Ubuntu 26.04 LTS, Rust integration and explicit IPC/capability configuration |
| Frontend build | **Vite** | Selected | In use since DEV-001 for the development server and production WebView bundle |
| Terminal emulation | xterm.js is a candidate, not preselected | **Open:** [ADR-017 (#234)](https://github.com/xavieryeo/SeeHow/issues/234) | Chosen on conformance, Unicode/IME, performance, accessibility and escape-sequence safety evidence |
| PTY and sessions | **Native Linux PTY managed from Rust** | Local PTY selected in [ADR-018](adr/ADR-018-native-pty.md). Process topology remains open in [ADR-003 (#157)](https://github.com/xavieryeo/SeeHow/issues/157). | Keeps process lifecycle and authority out of the WebView |
| Core runtime | **Rust** | Selected | Ownership-based memory safety, controlled concurrency, OS-facing integration and standalone/headless operation |
| TUI client | **Ink** | **Optional, deferred** | React rendering for a possible future Node.js TUI client, **not** for the windowed interface or its terminal emulator |
| CLI, automation and CI | Headless runtime protocol; simple client first | Required | The terminal execution core must function without a desktop window ([AC-11, #202](https://github.com/xavieryeo/SeeHow/issues/202)) |
| Execution isolation | Independent trusted broker for restricted and agent sessions; nono preferred initially | Architecture selected; implementation in M5 | The desktop shell, terminal output and agents must never be security authorities |

**Important:** React and Ink are not competing frontend languages. React is the UI model; React DOM renders the **desktop WebView**, while Ink renders a **TUI** inside another terminal. Neither is the workbench's terminal emulator, which ADR-017 selects. Choosing React for the desktop does *not* imply that Ink belongs in the roadmap, or that browser components can be reused directly in Ink.

The reasons below are **decision rationale**, not measurements. Every performance, portability or security claim that matters to the release must be validated.

## 2. Why a windowed desktop app instead of a TUI?

This is a **terminal-first engineering workbench** ([ADR-016, #233](https://github.com/xavieryeo/SeeHow/issues/233)): a first-class terminal plus the inspection a terminal alone cannot show. Its differentiators require spatially rich, simultaneous inspection and direct manipulation:

- Terminal sessions alongside command records, an on-demand inspector, a source/diff viewer and the actual enforcement status.
- Tabs, panes and resizable panels, command-block selection and copy ([#231](https://github.com/xavieryeo/SeeHow/issues/231)), context menus, hover explanations and accessible keyboard shortcuts.
- Interactive timelines, causal execution graphs, and policy and trust-boundary visualisations.
- High-density typography, syntax highlighting, graphical diff/comparison views and architecture graphs.

A TUI using Ratatui, iocraft or Ink can provide attractive keyboard-driven workflows and simpler remote SSH use; it cannot provide the same breadth of native pointer interactions, embedded web components and flexible graphics without considerable custom engineering or compromises. The objective is a first-class terminal surrounded by views a terminal cannot draw well: graphs, diffs and pointer-driven selection.

**Costs accepted:** more UI code, WebView dependencies, WebKitGTK integration, accessibility work and larger integration/testing scope. A windowed application is not intrinsically more secure or faster than a TUI.

**Preserved alternative:** the Rust execution core must remain headless with a versioned client protocol, allowing a lightweight CLI, future TUI, automated tests, CI and remote clients to use the same engine. **Graphical by default; headless by design** (PP-01). No business logic or security policy may be implemented solely in the desktop presentation layer.

## 3. Why TypeScript rather than Rust, JavaScript, Go or Python for the UI?

TypeScript is chosen for the **presentation layer**, not because it universally outperforms Rust or because it inherently makes UI attractive.

**Advantages for our use case:**

- Mature browser/WebView primitives for layout, text selection, accessibility, pointer input, CSS, streaming and canvas/SVG.
- Access to battle-tested editors, terminal emulators, docking systems, graph renderers, animations and chart libraries.
- Strong editor support, fast incremental iteration and fast feedback for visual experimentation.
- Static checking for UI state, events, discriminated unions and client/server message definitions.
- A clear division: TypeScript handles representation and interaction; Rust handles authority-bearing execution and runtime lifecycle.

**Trade-offs:** a JavaScript runtime and dependency ecosystem, bundle/performance budgeting, supply-chain exposure, compile-time types that disappear at runtime, and potential frontend/backend schema drift. Use strict TypeScript, validated inputs at each trust boundary and contract tests. **Types alone are not validation or authorisation.**

**Alternatives:** pure JavaScript loses static checking; Rust GUI frameworks such as egui/Slint can offer a more unified language/runtime but would forgo much of the browser-based editor/graph ecosystem; Go/Python desktop UI would also require more integration effort for the specified frontend features.

## 4. Why React rather than Svelte, Vue or a bespoke renderer?

React is selected for a stateful, componentised interface with long-lived terminal sessions, command records, live timelines, multiple workspaces and inspectors.

- Reusable UI composition and explicit ownership of interactive state.
- Existing integration ecosystem for **Monaco**, **xterm.js**, **Dockview**, **React Flow/Cytoscape**, charts and accessible headless primitives.
- Useful state and rendering patterns for progressively disclosing detailed diagnostic views.
- Shared TypeScript data contracts between visual components without forcing those contracts into the Rust core.

**Trade-offs:** reconciliation overhead, effect/state complexity, performance pitfalls during high-frequency streaming, and dependency weight. Avoid pushing entire event streams into global React state; in particular, keep terminal output on the renderer's own path. Batch updates, virtualise large lists, isolate hot render paths and measure responsiveness. Prefer mature, accessible primitives; introduce state-management libraries only when there is a concrete need.

**Not selected:** Svelte and Vue are credible alternatives, but their smaller ecosystem overlap with the named editor/docking/graph integrations increases our integration risk. React is **not** chosen because all other frameworks are less capable or because React determines final UI polish. The design system, interaction design and engineering discipline do.

## 5. Why Ink? And why not use it for the desktop interface?

[Ink](https://github.com/vadimdemedes/ink) is a **React renderer for command-line applications** built on terminal layout primitives. It is attractive if we later want a rich Node.js CLI/TUI:

- React-style components and hooks for terminal views.
- A keyboard-centric client useful over SSH.
- Reuse of **protocol types, business concepts and some non-DOM logic** with a TypeScript frontend.

Ink does **not** turn React components into desktop widgets. Its terminal components and layout constraints differ from React DOM; it does not substitute for browser-based Monaco, xterm.js, interactive graph canvases or unconstrained pointer-based docking. Terminal mouse support depends on terminals/libraries and must be validated separately; we should not promise desktop-equivalent mouse UX from Ink.

**Decision:** no Ink dependency in the current roadmap (M0–M8). Start with a minimal headless test/CLI client. Reconsider Ink when a genuinely interactive terminal client is justified; compare it with **Ratatui** (Rust, fewer runtime/language boundaries) and a conventional non-interactive Rust CLI. No second execution core should be created for a TUI.

## 6. Why Rust for the execution core, security components and OS integration?

The application will execute or coordinate potentially untrusted workflows, manage multiple asynchronous operations and interact with operating-system isolation mechanisms. Rust fits this role:

- Ownership/borrowing and type systems prevent many common memory-safety defects in safe Rust.
- Strong modelling of session, process and command states, typed errors, permission decisions and cancellation/lifecycle transitions.
- Async I/O/concurrency (Tokio is a candidate, not mandated) for PTY I/O, streaming, sessions and subprocess supervision.
- Direct integration with filesystem/process/network APIs and Linux-specific enforcement primitives.
- Headless executables and reusable crates that are not coupled to a desktop UI framework.
- Fits Tauri's Rust-side APIs while permitting an **independently executable** runtime and separate trusted broker.

**Costs:** a steep learning curve, compile times, more complex ownership/async code and platform-specific integration work. Do not use Rust where a maintained library is more appropriate; do not treat Rust memory safety as proof of whole-system security. Unsafe code, FFI, logic errors, credential handling, shell commands and sandbox misconfiguration remain security-relevant.

**Boundary:** the process that hosts terminal sessions (and, later, any agent orchestration) is **not** automatically a trusted execution broker. A native user shell runs with the user's own authority. Restricted and agent sessions need independently mediated, scoped operations that terminal output, model output, frontend compromise and runtime compromise cannot bypass within the documented threat model ([#205](https://github.com/xavieryeo/SeeHow/issues/205), [#240](https://github.com/xavieryeo/SeeHow/issues/240)). Whether components are packaged as managed child processes or a daemon is tracked separately (ADR-003/ADR-004).

## 7. Why Tauri rather than Electron?

**Selected: Tauri** ([ADR-001](adr/ADR-001-desktop-shell.md), accepted 2026-11-29). This is not a benchmark result. Its Rust host and operating-system WebView pair naturally with the selected TypeScript/React frontend and Rust runtime.

| Dimension | Tauri — selected | Electron — not selected |
|---|---|---|
| Rendering | System WebKitGTK on Ubuntu 26.04 LTS | App-bundled Chromium; more consistent engine version |
| Native application layer | Rust | Node.js main process (Rust services can still be used) |
| Packaging | Typically avoids bundling a complete browser engine | Bundles browser runtime and brings its own update surface |
| UI ecosystem | Browser-based React/TypeScript and web libraries | Browser-based React/TypeScript and web libraries |
| IPC boundary | WebView-to-Rust commands/events with configurable capabilities | Renderer-to-main IPC; requires explicit preload and permission design |
| Primary concern | WebView feature/behaviour variance and Linux dependencies | Packaging/runtime size, bundled Chromium maintenance and privileged main-process surface |
| Security verdict | **No automatic sandboxing of terminal or agent workloads** | **No automatic sandboxing of terminal or agent workloads** |

Tauri's frontend capability restrictions help reduce what a compromised WebView can request; **they do not restrict arbitrary Rust code in the host** and cannot replace our **independent execution broker**. Every command exposed to the UI is a potential privileged entry point. Avoid a generic shell command, unrestricted filesystem API or user-configurable network proxy in the shell. Restrict IPC commands by capability and validate inputs in the trusted boundary.

**Validation that continues after acceptance — [ADR-001 / issue #1](https://github.com/xavieryeo/SeeHow/issues/1):**

1. Verify selectable text, accessibility and keyboard/mouse behaviour.
2. Verify terminal renderer and PTY interaction (engine chosen in ADR-017, #234) and diff rendering.
3. Test tabs, panes and resizing, large execution graphs and sustained high-output terminal sessions.
4. Test WebKitGTK behavior, packaged builds and prerequisites on Ubuntu 26.04 LTS (x86-64).
5. Validate desktop-to-headless runtime protocol, event ordering, cancellation, process shutdown and restart.
6. Threat-model and test frontend compromise attempts, command allowlists, input validation, CSP and the broker boundary.
7. Measure reference hardware cold start, memory, rendering latency, distribution and update maintenance.
8. If one of these exposes a material Tauri blocker, record it in a new ADR and compare Electron for that capability.

**Revisit rule:** reconsider Electron only if a required capability fails on Tauri and Electron is materially better for it on Ubuntu 26.04 LTS. No production claim that Tauri is conclusively smaller, faster or safer is accepted without a controlled comparison.

## 8. System boundary diagram

```text
+--------------------------------------------------------------+
| Windowed desktop client (React + TypeScript, DOM in WebView) |
| Views: terminal tabs/panes, command records, inspector,      |
| change review, security status                               |
+------------------------+-------------------------------------+
                         | constrained desktop IPC
+------------------------v-------------------------------------+
| Tauri Rust shell: windows, lifecycle, minimal adapters       |
| NOT a security authority                                     |
+------------------------+-------------------------------------+
                         | versioned authenticated client API
+------------------------v-------------------------------------+
| Headless Rust execution core                                 |
| PTY sessions / transports / command records / events         |
+------------------------+-------------------------------------+
                         | capability-bearing request only
+------------------------v-------------------------------------+
| Independent trusted execution broker / policy enforcement    |
+------------------------+-------------------------------------+
                         | scoped, verified execution
+------------------------v-------------------------------------+
| Isolation backend: nono first; alternatives later            |
+--------------------------------------------------------------+

Optional clients via the same runtime API:
  - minimal CLI / test harness (required)
  - Ink or Ratatui TUI client (deferred)
  - remote / CI clients (later)
```

This is a **logical separation**, not yet a commitment to process count, transport, authentication mechanism or packaging topology. ADR-002 through ADR-006 address those details. Capability decisions must be verified at the actual enforcement boundary, not inferred from a UI indicator. The optional native agent runtime (M9, #233) is not shown.

## 8.1 Platform support

Ubuntu 26.04 LTS (x86-64) is the only target for the desktop client, headless runtime and execution-security work. The graphical client requires native Wayland, with GNOME as the reference desktop. Headless components have no display requirement. Use that release for builds, CI, packaging and verification. Desktop hardening and restricted or agent execution have separate verification requirements. [ADR-014](adr/ADR-014-platform-support.md)

## 9. Explicitly deferred choices

| Technology | Position |
|---|---|
| Tailwind, Radix/shadcn, Motion | Design-system candidates, not prerequisites |
| Zustand | Optional frontend state-management helper |
| Dockview, Monaco | Feature-specific integration candidates requiring proof of concept |
| xterm.js | Terminal engine candidate; decided by [ADR-017 (#234)](https://github.com/xavieryeo/SeeHow/issues/234) on prototype evidence |
| React Flow, Cytoscape, ECharts | Visualisation candidates, chosen per graph/chart workload |
| Tokio | Rust async runtime candidate |
| SQLite | Preferred local persistence |
| JSON-RPC vs other typed IPC | Deferred to ADR-002 |
| nono | Preferred initial external sandbox; evaluate its actual assurance and integration constraints |

## 10. References and decision maintenance

- [Tauri architecture](https://v2.tauri.app/concept/architecture/)
- [Tauri security model](https://v2.tauri.app/security/) and [capabilities](https://v2.tauri.app/security/capabilities/)
- [Ink: React for CLIs](https://github.com/vadimdemedes/ink)
- [React documentation](https://react.dev/)
- [TypeScript documentation](https://www.typescriptlang.org/docs/)
- [Rust language](https://www.rust-lang.org/)

Changes to selected technologies require documented alternatives, migration cost, security impact and a linked ADR or issue. This document describes **why** the stack is chosen, not an unreviewed dependency list or a promise of cross-platform security parity.
