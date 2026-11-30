# SeeHow

<img src="docs/design/seehow.svg" width="80" height="80" alt="" />

The desktop app shows a React welcome screen inside a native Tauri window. React code lives in `frontend/src/`, React tests in `frontend/tests/`, and the native host in `src-tauri/`. The top-level `tests/` directory holds checks that read the desktop project or launch the built app.

## Set up on Ubuntu 26.04 LTS

Ubuntu 26.04 LTS (x86-64) is the project’s only target platform for development, builds, testing and packaging. The desktop app requires a native Wayland session. GNOME on Wayland is the reference desktop. X11 and XWayland are unsupported. Run these commands from the repository root on that platform. [Platform decision](docs/architecture/adr/ADR-014-platform-support.md)

```sh
sudo apt-get update
sudo apt-get install -y curl wget file build-essential pkg-config libwebkit2gtk-4.1-dev \
  libssl-dev librsvg2-dev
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

To run the desktop smoke test, install the same WebKit driver and headless Mutter compositor used by CI.

```sh
sudo apt-get install -y webkitgtk-webdriver python3-selenium python3-dbus procps dbus-daemon mutter libegl-mesa0 libgl1-mesa-dri
```

## Develop and build

- To open the component showcase, run `pnpm dev` and visit `http://127.0.0.1:1420/tests/showcase.html`.
- To work on the app, run `pnpm run desktop:dev` from a Wayland desktop session. It opens the native window and reloads the frontend as you edit.
- To build a release executable, run `pnpm run desktop:build`. It builds the frontend and writes the desktop executable to `src-tauri/target/release/seehow`.

## Run the headless terminal proof

On Ubuntu 26.04 LTS x86-64, run the following command from the repository root with the pinned Rust toolchain. The tests start real Bash sessions, exchange bytes, resize a terminal, interrupt a foreground job and verify exit and cleanup. They run independently of the desktop build and require no display. [PTY decision and test evidence](docs/architecture/adr/ADR-018-native-pty.md)

```sh
cargo test --locked --manifest-path crates/seehow-pty/Cargo.toml
```

## Window controls on Wayland

The desktop app always uses its custom title bar. Drag the title in the center to move the window. Double-click it or use the square button to maximize or restore. The adjacent buttons minimize and close. The Menu contains About and Quit. Browser preview uses the browser’s own window controls.

Press **F10** to open the application menu, **Tab** to move between actions, **Enter** to activate one, and **Escape** to dismiss the menu or About dialog. **Ctrl+Q** closes the single window. The About dialog returns keyboard focus to Menu.

The local main window can query maximization, toggle it, start dragging, minimize and close. The UI re-reads maximization when the viewport resizes or regains focus. The application registers no custom Rust commands. The production content policy permits connections to the local Tauri IPC endpoint.

## Run the tests

After setup, run these steps in order from the repository root to reproduce the CI checks.

**1. Check the frontend and security settings.** The first two commands check formatting and lint. `pnpm test` runs the React interaction tests and static capability checks. The build then type-checks the frontend and produces the assets used by both desktop steps below.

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

**3. Test the built app.** Compile the release executable using the frontend assets from step 1. The smoke test starts a private Mutter Wayland session with XWayland disabled. It checks the custom title bar, drag and double-click, resizing, maximize/restore, minimize/reactivate, keyboard navigation and close. It also checks the startup error for an unavailable Wayland display, rejection of a request to enable system decorations, and the welcome button. It saves the release screenshots in the repository root, including one for each explicit theme. The same test then opens the Vite development showcase in WebKitGTK and exercises the controls with reduced motion enabled.

```sh
cargo build --locked --release --features tauri/custom-protocol --manifest-path src-tauri/Cargo.toml
/usr/bin/python3 tests/desktop-smoke.py
```

Markdown, documentation and licence changes skip CI. The canonical product mark at `docs/design/seehow.svg` is a bundled app asset and triggers CI. A pull request that also changes code, tests, or configuration runs the checks in the **Desktop / linux-x64** job. A successful run publishes the tested executable and the `desktop-smoke-screenshot` artifact. [CI workflow](.github/workflows/ci.yml)
