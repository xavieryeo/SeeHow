# ADR-001 — Select the desktop shell (Tauri vs Electron)

- **Status:** Accepted — Tauri
- **Date:** 2026-11-27 (proposed); 2026-11-29 (accepted)
- **Issue:** [#1](https://github.com/xavieryeo/lets-see/issues/1)
- **Scope:** Desktop host only; the independent execution broker is a separate security concern
- **Supporting rationale:** [Technology stack](../technology-stack.md)

## Context

The product is a terminal-first engineering workbench ([ADR-016, #233](https://github.com/xavieryeo/lets-see/issues/233)). It needs a native PTY-backed terminal with tabs and panes, command records, inspectors, source and diff review and execution graphs, rendered with React and TypeScript. It also requires a Rust execution core that can run without the desktop client. We must not confuse a desktop framework's IPC restrictions with workload isolation.

This ADR was proposed when the product was an AI agent engineering workbench. The options and decision drivers below apply to both directions.

## Options

1. **Tauri:** Rust host + operating-system WebView, smaller bundled rendering surface, direct Rust integration, WebKitGTK version and feature availability.
2. **Electron:** bundled Chromium + Node main process, consistent renderer and strong desktop ecosystem, larger packaged browser/update surface; Rust runtime still separate.
3. **Native Rust UI or TUI:** possible longer-term experiment; presently compromises web-based editor/docking/graph integration or requires substantial custom work.

## Decision

**Use Tauri.** Accepted on 2026-11-29 on the evidence of DEV-001 ([#223](https://github.com/xavieryeo/lets-see/issues/223)) and DEV-002 ([#224](https://github.com/xavieryeo/lets-see/issues/224)). A Tauri 2 host with a React frontend builds and runs on Ubuntu 26.04 LTS (x86-64) under native Wayland. It grants five window permissions, has no custom commands or plugins and uses a restrictive production CSP. CI runs the release executable under headless Mutter with XWayland disabled.

Electron is no longer kept as a live fallback. Windowed UI, TypeScript, React and the headless Rust core were selected independently of this decision.

## Platform scope

Desktop builds, verification and security engineering target a native GNOME Wayland session on Ubuntu 26.04 LTS (x86-64). [ADR-014](ADR-014-platform-support.md)

## Decision drivers

1. Rendering fidelity for the actual workbench interactions.
2. Safety and auditable minimality of frontend-to-native APIs.
3. Operational separation from headless runtime and trusted broker.
4. Packaging, updates and prerequisites on Ubuntu 26.04 LTS.
5. Startup, memory and sustained-streaming responsiveness measured on reference hardware.
6. Maintenance and contributor cost.

## Evidence

Verified before acceptance:

- A least-privilege IPC configuration, with negative tests for unregistered commands and denied window operations (`tests/security.test.mjs`, `tests/desktop-smoke.py`).
- Native Wayland launch, custom window controls and keyboard navigation in CI on Ubuntu 26.04 LTS. Physical GNOME sessions and screen-reader output are not yet verified.

Not yet collected. These are now validation work for later milestones, not preconditions:

- Terminal renderer and PTY interaction: engine choice in ADR-017 ([#234](https://github.com/xavieryeo/lets-see/issues/234)), DEV-009 ([#295](https://github.com/xavieryeo/lets-see/issues/295)) and DEV-010 ([#296](https://github.com/xavieryeo/lets-see/issues/296)).
- Lifecycle, versioned protocol, cancellation and recovery after runtime termination: DEV-006 ([#228](https://github.com/xavieryeo/lets-see/issues/228)).
- Keyboard, mouse, accessibility, clipboard and theme behaviour on packaged builds, and reproducible startup, memory and rendering measurements: DEV-007 ([#229](https://github.com/xavieryeo/lets-see/issues/229)).
- Diff rendering and large interactive graphs: [#111](https://github.com/xavieryeo/lets-see/issues/111), [#97](https://github.com/xavieryeo/lets-see/issues/97) and [#112](https://github.com/xavieryeo/lets-see/issues/112).

Markdown streaming and Monaco editing were evidence for the agent-first product and are no longer required.

## Consequences

- Tauri's Rust host remains privileged. Every command exposed to the WebView is a privileged entry point and must not execute unrestricted workloads. Capability restrictions do not replace the independent broker.
- If later validation finds a material Tauri blocker on Ubuntu 26.04 LTS, record it in a new ADR that supersedes this one and compare Electron for that capability.
- Acceptance is not a benchmark result. Performance claims still need the measurements above.
