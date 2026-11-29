# ADR-014 — Ubuntu 26.04 LTS (x86-64) platform scope

- **Status:** Platform selected. Component verification is tracked separately.
- **Issue:** [#168](https://github.com/xavieryeo/lets-see/issues/168)
- **Related:** [ADR-001](ADR-001-desktop-shell.md), [DEV-001 #223](https://github.com/xavieryeo/lets-see/issues/223), [DEV-007 #229](https://github.com/xavieryeo/lets-see/issues/229)

## Decision and rationale

Ubuntu 26.04 LTS (x86-64) is the project's only target platform. Use it for desktop and headless development, builds, CI, interactive verification, packaging, benchmarks and execution-security engineering. A single release keeps system dependencies, WebKitGTK behavior and test results comparable. The GitHub Actions runner is `ubuntu-26.04`.

The graphical application requires native Wayland. GNOME on Wayland is the reference desktop, and CI uses its Mutter compositor with XWayland disabled. X11 sessions and XWayland clients are outside the support scope. Headless components do not require a display.

| Component | Verification on Ubuntu 26.04 LTS (x86-64) |
| --- | --- |
| Desktop UI and Tauri host | Build with WebKitGTK and exercise the release window and its controls on native Wayland. |
| Headless runtime | Run the applicable lifecycle and integration tests. |
| Desktop IPC and privileged operations | Check CSP, capability permissions and dependency provenance. |
| Independent execution broker and isolation backends | Verify enforcement and failure behavior for each backend before claiming a guarantee. |

Test records should identify the environment actually used. A past run on another distribution or Ubuntu release is historical evidence. Adding a target requires a new platform decision.

## Security and fail-closed behavior

Desktop IPC minimization, content security policy, input validation and dependency assurance remain required. Capability-bearing agent operations must be denied when a verified enforcement backend is unavailable; no unrestricted compatibility mode is permitted. DEV-001 exposes no agent execution operations.

## Alternatives

- Ubuntu 26.04 LTS (x86-64) gives the project one native build environment and one platform for validating isolation.
- Dual-platform desktop with Linux-only enforcement: preserves more desktop portability but adds CI and validation effort that is not needed now.
- Full multi-platform security parity: increases platform-specific implementation and verification substantially.

## Verification and follow-up

DEV-001 (#223) and DEV-002 (#224) delivered the native desktop build, lockfiles and interactive smoke checks. DEV-007 tracks installer packaging and measured compatibility on Ubuntu 26.04 LTS (x86-64). Retain framework-neutral runtime boundaries. ADR-001 was accepted on 2026-11-29 ([ADR-001](ADR-001-desktop-shell.md)), and #168 tracks validation evidence.
