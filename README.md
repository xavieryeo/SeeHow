# lets-see

The desktop app shows a React welcome screen inside a native Tauri window. React code lives in `frontend/src/`, React tests in `frontend/tests/`, and the native host in `src-tauri/`. The top-level `tests/` directory holds checks that read the desktop project or launch the built app.

## What the seven tests check

| Test | What passing tells you | Source |
| --- | --- | --- |
| 1. Welcome screen | On first render, the screen shows the app name, explains that agent execution is still unavailable, and says “Ready to test.” | [React tests](frontend/tests/App.test.tsx) |
| 2. Click and reset | Clicking “Run UI check” changes the status and offers “Reset check.” Clicking again restores the original button and status. | [React tests](frontend/tests/App.test.tsx) |
| 3. Desktop permissions | The main window has an empty native permission list. The configuration disables the global Tauri API and local-file protocol, grants remote pages no access, and points development at the local server. | [Security tests](tests/security.test.mjs) |
| 4. Web content policy | The production policy blocks outgoing connections and embedded objects. The development policy allows the local WebSocket that sends live updates. | [Security tests](tests/security.test.mjs) |
| 5. Native commands and plugins | The Rust entry point contains no custom command declarations, command handler registration, or plugin registration. | [Security tests](tests/security.test.mjs) |
| 6. Desktop window | Tauri’s compiled configuration defines one window labeled `main`, titled `lets-see`, with the system title bar and controls. | [Rust test](src-tauri/src/main.rs) |
| 7. Built app | The Linux executable opens, loads its bundled welcome screen, and completes the click-and-reset flow in WebKitGTK. The test saves a screenshot after the first click. | [Desktop smoke test](tests/desktop-smoke.py) |

Tests 1 and 2 render React in a simulated browser. Test 7 repeats the interaction in the built desktop app so it also checks that Tauri can load and run the bundled frontend.

## Run the tests

Run these commands from the repository root with the pinned Node and pnpm versions. The first five checks need only the JavaScript dependencies.

```sh
pnpm install --frozen-lockfile
pnpm test
```

For the window test, install the Rust toolchain and Linux desktop build dependencies, then build the frontend assets that Tauri reads. See the [Linux setup guide](docs/engineering/dev-001-bootstrap.md#run-on-linux-ubuntu-2404).

```sh
pnpm run build
cargo test --locked --manifest-path src-tauri/Cargo.toml
```

For the smoke test, use the Linux build and smoke-test prerequisites listed in the [CI workflow](.github/workflows/ci.yml). After the frontend build, compile the release executable and run it under a virtual display.

```sh
cargo build --locked --release --features tauri/custom-protocol --manifest-path src-tauri/Cargo.toml
TAURI_WEBVIEW_AUTOMATION=true dbus-run-session -- xvfb-run -a /usr/bin/python3 tests/desktop-smoke.py
```

On pull requests, the **Desktop / linux-x64** job runs all seven checks. A successful run publishes the tested executable and the `desktop-smoke-screenshot` artifact.
