import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

// Read the desktop settings and Rust source directly so these checks can run without opening a window.
const config = JSON.parse(
  readFileSync(
    new URL("../src-tauri/tauri.conf.json", import.meta.url),
    "utf8",
  ),
);
const host = readFileSync(
  new URL("../src-tauri/src/main.rs", import.meta.url),
  "utf8",
);

test("bootstrap explicitly grants no native permissions or remote capability", () => {
  // The page should have no global Tauri API. Only the main window should be
  // listed, with an empty permission list and no access granted to remote pages.
  assert.equal(config.app.withGlobalTauri, false);
  assert.deepEqual(
    config.app.security.capabilities.map(
      ({ windows, permissions, remote }) => ({
        windows,
        permissions,
        remote,
      }),
    ),
    [{ windows: ["main"], permissions: [], remote: undefined }],
  );
  // Keep Tauri's protocol for reading local files disabled.
  assert.equal(config.app.security.assetProtocol.enable, false);
  // Development loads from this machine. The main window uses the default bundled page in production.
  assert.equal(config.build.devUrl, "http://127.0.0.1:1420");
  assert.equal(config.app.windows[0].url, undefined);
});

test("production CSP is separate from development HMR policy", () => {
  // The shipped page should block outgoing connections and embedded objects.
  // Its content security policy should also exclude unsafe code and network URLs.
  const csp = config.app.security.csp;
  assert.match(csp, /connect-src 'none'/);
  assert.match(csp, /object-src 'none'/);
  assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval|https?:|wss?:/);
  // During development, the local server uses a WebSocket to send live updates.
  assert.match(config.app.security.devCsp, /ws:\/\/127\.0\.0\.1:1420/);
});

test("host has no custom invoke handler or plugin registration", () => {
  // Look for Rust declarations that would add a command, connect commands to the UI, or load a plugin.
  assert.doesNotMatch(host, /\.invoke_handler\s*\(|\.plugin\s*\(/);
  assert.doesNotMatch(host, /#\[tauri::command\]/);
});
