# lets-see

The desktop app shows a React welcome screen inside a native Tauri window. React code lives in `frontend/src/`, React tests in `frontend/tests/`, and the native host in `src-tauri/`. The top-level `tests/` directory holds checks that read the desktop project or launch the built app.

## Set up on Ubuntu 26.04 LTS

Ubuntu 26.04 LTS (x86-64) is the project’s only target platform for development, builds, testing and packaging. Run these commands from the repository root on that platform. [Platform decision](docs/architecture/adr/ADR-014-platform-support.md)

```sh
sudo apt-get update
sudo apt-get install -y curl wget file build-essential pkg-config libwebkit2gtk-4.1-dev \
  libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev
```

Install Rust with rustup, then load Cargo into the current shell. Running `rustc` from the repository root selects the toolchain pinned in `rust-toolchain.toml`.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
. "$HOME/.cargo/env"
rustc --version
```

Install and load nvm in your shell, then run the commands below. nvm reads the Node.js version from `.nvmrc`, and Corepack selects the pnpm version pinned in `package.json`. [nvm installation instructions](https://github.com/nvm-sh/nvm#installing-and-updating)

```sh
nvm install
nvm use
corepack enable pnpm
pnpm install --frozen-lockfile
```

To run the desktop smoke test, install the same WebKit driver and virtual display tools used by CI.

```sh
sudo apt-get install -y webkitgtk-webdriver python3-selenium xvfb xauth dbus-daemon
```

## Develop and build

- To work on the app, run `pnpm run desktop:dev` from a graphical desktop session. It opens the native window and reloads the frontend as you edit.
- To build a release executable, run `pnpm run desktop:build`. It builds the frontend and writes the desktop executable to `src-tauri/target/release/lets-see`.

## What the seven tests check

| Test                           | What passing tells you                                                                                                                                                                                   | Source                                       |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| 1. Welcome screen              | On first render, the screen shows the app name, explains that agent execution is still unavailable, and says “Ready to test.”                                                                            | [React tests](frontend/tests/App.test.tsx)   |
| 2. Click and reset             | Clicking “Run UI check” changes the status and offers “Reset check.” Clicking again restores the original button and status.                                                                             | [React tests](frontend/tests/App.test.tsx)   |
| 3. Desktop permissions         | The main window has an empty native permission list. The configuration disables the global Tauri API and local-file protocol, grants remote pages no access, and points development at the local server. | [Security tests](tests/security.test.mjs)    |
| 4. Web content policy          | The production policy blocks outgoing connections and embedded objects. The development policy allows the local WebSocket that sends live updates.                                                       | [Security tests](tests/security.test.mjs)    |
| 5. Native commands and plugins | The Rust entry point contains no custom command declarations, command handler registration, or plugin registration.                                                                                      | [Security tests](tests/security.test.mjs)    |
| 6. Desktop window              | Tauri’s compiled configuration defines one window labeled `main`, titled `lets-see`, with the system title bar and controls.                                                                             | [Rust test](src-tauri/src/main.rs)           |
| 7. Built app                   | The Linux executable opens, loads its bundled welcome screen, and completes the click-and-reset flow in WebKitGTK. The test saves a screenshot after the first click.                                    | [Desktop smoke test](tests/desktop-smoke.py) |

Tests 1 and 2 render React in a simulated browser. Test 7 repeats the interaction in the built desktop app so it also checks that Tauri can load and run the bundled frontend.

## Run the tests

After setup, run these steps in order from the repository root to reproduce the CI checks.

**1. Check the frontend and security settings.** The first two commands check formatting and lint. `pnpm test` runs the two React tests and three security checks. The build then type-checks the frontend and produces the assets used by both desktop steps below.

```sh
pnpm run format:check
pnpm run lint
pnpm test
pnpm run build
```

**2. Check the native host.** Check Rust formatting, run Clippy, and run the window configuration test.

```sh
cargo fmt --manifest-path src-tauri/Cargo.toml -- --check
cargo clippy --manifest-path src-tauri/Cargo.toml --locked --all-targets -- -D warnings
cargo test --locked --manifest-path src-tauri/Cargo.toml
```

**3. Test the built app.** Compile the release executable using the frontend assets from step 1. The smoke test launches it under a virtual display, clicks and resets the button, and saves `desktop-smoke.png`.

```sh
cargo build --locked --release --features tauri/custom-protocol --manifest-path src-tauri/Cargo.toml
TAURI_WEBVIEW_AUTOMATION=true dbus-run-session -- xvfb-run -a /usr/bin/python3 tests/desktop-smoke.py
```

Pull requests that change only Markdown files, files under `docs/`, or the root `LICENSE` skip CI. A pull request that also changes code, tests, or configuration runs all seven checks in the **Desktop / linux-x64** job. A successful run publishes the tested executable and the `desktop-smoke-screenshot` artifact. [CI workflow](.github/workflows/ci.yml)
