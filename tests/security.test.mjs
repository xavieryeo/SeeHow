import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

// Read the desktop settings and Rust sources directly so these checks can run without opening a window.
const root = fileURLToPath(new URL("..", import.meta.url));
const tauriDir = join(root, "src-tauri");
const readText = (path) => readFileSync(join(root, path), "utf8");
const config = JSON.parse(readText("src-tauri/tauri.conf.json"));
const packageJson = JSON.parse(readText("package.json"));
const cargoToml = readText("src-tauri/Cargo.toml");

// Every Rust file in the desktop host, including the build script, so a
// command or plugin added in a new module is checked like one in main.rs.
const hostSources = [
  ...readdirSync(join(tauriDir, "src"), {
    recursive: true,
    withFileTypes: true,
  })
    .filter((entry) => entry.isFile() && entry.name.endsWith(".rs"))
    .map((entry) => join(entry.parentPath, entry.name)),
  join(tauriDir, "build.rs"),
].map((path) => ({
  path: relative(root, path),
  text: readFileSync(path, "utf8"),
}));

// Commands and plugins the WebView may reach. Each entry is a privileged entry
// point. DEV-006 (#228) adds the first commands here, with review.
const allowedCommands = [];
const allowedPlugins = [];

test("only the local Linux main window has the five title-bar permissions", () => {
  // The page should have no global Tauri API. Only the main window should be
  // listed, with an exact permission list and local content only.
  assert.equal(config.app.withGlobalTauri, false);
  assert.deepEqual(config.app.security.capabilities, [
    {
      identifier: "desktop-window",
      description: "Window controls for the local main webview",
      windows: ["main"],
      platforms: ["linux"],
      permissions: [
        "core:window:allow-is-maximized",
        "core:window:allow-start-dragging",
        "core:window:allow-toggle-maximize",
        "core:window:allow-minimize",
        "core:window:allow-close",
      ],
    },
  ]);
  // Keep Tauri's protocol for reading local files disabled.
  assert.equal(config.app.security.assetProtocol.enable, false);
  // Development loads from this machine. The main window uses the default bundled page in production.
  assert.equal(config.build.devUrl, "http://127.0.0.1:1420");
  assert.equal(config.app.windows[0].url, undefined);
});

test("capabilities and permissions are defined only in tauri.conf.json", () => {
  // Tauri can also read capability and permission files from these folders.
  // Keeping them out means the test above sees every grant.
  for (const folder of ["capabilities", "permissions"]) {
    assert.equal(
      existsSync(join(tauriDir, folder)),
      false,
      `src-tauri/${folder} would add grants outside tauri.conf.json`,
    );
  }
});

test("production CSP is separate from development HMR policy", () => {
  // The shipped page should block outgoing connections and embedded objects.
  // Its content security policy should also exclude unsafe code and network URLs.
  const csp = config.app.security.csp;
  assert.match(csp, /(?:^|; )connect-src ipc:\/\/localhost;/);
  assert.match(csp, /object-src 'none'/);
  assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval|https?:|wss?:/);
  // During development, the local server uses a WebSocket to send live updates.
  assert.match(config.app.security.devCsp, /ws:\/\/127\.0\.0\.1:1420/);
});

test("host source defines only allowlisted commands", () => {
  // Find every command attribute, including `#[command]` after `use tauri::command`.
  const attribute = /#\[\s*(?:tauri::)?command\b/g;
  const definition =
    /#\[\s*(?:tauri::)?command\b[^\]]*\]\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?fn\s+(\w+)/g;
  for (const { path, text } of hostSources) {
    const names = [...text.matchAll(definition)].map((match) => match[1]);
    assert.equal(
      names.length,
      [...text.matchAll(attribute)].length,
      `${path} has a command attribute this test cannot attribute to a function`,
    );
    for (const name of names) {
      assert.ok(
        allowedCommands.includes(name),
        `${path} defines command ${name}, which is not in allowedCommands`,
      );
    }
  }
});

test("host source registers only allowlisted commands and plugins", () => {
  for (const { path, text } of hostSources) {
    // Commands reach the WebView through invoke_handler and generate_handler!.
    for (const match of text.matchAll(/generate_handler!\s*\[([^\]]*)\]/g)) {
      const names = match[1]
        .split(",")
        .map((name) => name.trim().split("::").pop())
        .filter(Boolean);
      for (const name of names) {
        assert.ok(
          allowedCommands.includes(name),
          `${path} registers command ${name}, which is not in allowedCommands`,
        );
      }
    }
    if (allowedCommands.length === 0) {
      assert.doesNotMatch(
        text,
        /\.invoke_handler\s*\(|generate_handler!/,
        `${path} registers a command handler`,
      );
    }
    // Plugins are registered with .plugin(crate_name::init()) or a builder.
    const plugins = [...text.matchAll(/\.plugin\s*\(\s*([A-Za-z_]\w*)/g)].map(
      (match) => match[1],
    );
    for (const plugin of plugins) {
      assert.ok(
        allowedPlugins.includes(plugin),
        `${path} registers plugin ${plugin}, which is not in allowedPlugins`,
      );
    }
  }
});

test("no Tauri plugin packages are installed beyond the allowlist", () => {
  // Rust plugin crates are named tauri-plugin-*; their JavaScript bindings are @tauri-apps/plugin-*.
  const crates = [
    ...cargoToml.matchAll(
      /^\s*(tauri-plugin-[\w-]+)\s*=|\.dependencies\.(tauri-plugin-[\w-]+)\]/gm,
    ),
  ].map((match) => (match[1] ?? match[2]).replaceAll("-", "_"));
  const packages = Object.keys({
    ...packageJson.dependencies,
    ...packageJson.devDependencies,
  })
    .filter((name) => name.startsWith("@tauri-apps/plugin-"))
    .map((name) => `tauri_plugin_${name.slice("@tauri-apps/plugin-".length)}`)
    .map((name) => name.replaceAll("-", "_"));
  for (const plugin of new Set([...crates, ...packages])) {
    assert.ok(
      allowedPlugins.includes(plugin),
      `${plugin} is installed but not in allowedPlugins`,
    );
  }
});

test("every host crate root forbids unsafe code", () => {
  // The compiler enforces the attribute; this keeps it from being removed.
  const roots = ["src/main.rs", "src/lib.rs"].filter((path) =>
    existsSync(join(tauriDir, path)),
  );
  assert.ok(roots.length > 0);
  for (const path of roots) {
    assert.match(
      readFileSync(join(tauriDir, path), "utf8"),
      /^#!\[forbid\(unsafe_code\)\]/m,
      `src-tauri/${path} must keep #![forbid(unsafe_code)]`,
    );
  }
});
