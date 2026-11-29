import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { WindowBar } from "../src/WindowBar";

const desktop = {
  isMaximized: vi.fn(async () => false),
  startDragging: vi.fn(async () => {}),
  toggleMaximize: vi.fn(async () => {}),
  minimize: vi.fn(async () => {}),
  close: vi.fn(async () => {}),
};
let host: HTMLElement;
let root: Root;
beforeEach(() => {
  vi.resetAllMocks();
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  host = document.createElement("div");
  document.body.append(host);
  root = createRoot(host);
});
afterEach(async () => {
  await act(() => root.unmount());
  host.remove();
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: false });
});
async function render() {
  await act(() => root.render(<WindowBar desktop={desktop} />));
}
function button(label: string) {
  const el = host.querySelector<HTMLButtonElement>(
    `button[aria-label="${label}"]`,
  );
  if (!el) throw new Error(`Missing ${label} button`);
  return el;
}
async function key(key: string, options: KeyboardEventInit = {}) {
  await act(() => {
    window.dispatchEvent(new KeyboardEvent("keydown", { key, ...options }));
  });
}

it("reads the initial OS state and refreshes after resize, focus and toggle", async () => {
  desktop.isMaximized.mockResolvedValue(true);
  await render();
  expect(button("Restore")).toBeTruthy();
  desktop.isMaximized.mockResolvedValue(false);
  await act(() => {
    window.dispatchEvent(new Event("resize"));
  });
  desktop.isMaximized.mockResolvedValue(true);
  await act(() => button("Maximize").click());
  expect(desktop.toggleMaximize).toHaveBeenCalledTimes(1);
  expect(button("Restore")).toBeTruthy();
  desktop.isMaximized.mockResolvedValue(false);
  await act(() => {
    window.dispatchEvent(new Event("focus"));
  });
  expect(button("Maximize")).toBeTruthy();
});
it("keeps buttons outside the drag target", async () => {
  await render();
  const title = host.querySelector<HTMLSpanElement>(".window-title")!;
  function pointer(type: string, x: number) {
    return new MouseEvent(type, {
      bubbles: true,
      buttons: 1,
      clientX: x,
    });
  }
  await act(() => {
    title.dispatchEvent(pointer("mousedown", 10));
    title.dispatchEvent(pointer("mousemove", 11));
  });
  expect(desktop.startDragging).not.toHaveBeenCalled();
  await act(() => {
    title.dispatchEvent(pointer("mousemove", 25));
    button("Minimize").dispatchEvent(pointer("mousedown", 10));
    button("Minimize").dispatchEvent(pointer("mousemove", 25));
    button("Minimize").click();
  });
  expect(desktop.startDragging).toHaveBeenCalledTimes(1);
  expect(desktop.minimize).toHaveBeenCalledTimes(1);
});
it("moves keyboard focus into and out of the menu and ignores held shortcuts", async () => {
  await render();
  await key("F10");
  expect(document.activeElement?.textContent).toBe("About lets-see");
  await key("F10", { repeat: true });
  expect(host.querySelector("details")?.open).toBe(true);
  await key("Escape");
  expect(host.querySelector("details")?.open).toBe(false);
  expect(document.activeElement).toBe(host.querySelector("summary"));
  await key("q", { ctrlKey: true });
  await key("q", { ctrlKey: true, repeat: true });
  await key("q", { ctrlKey: true, altKey: true });
  expect(desktop.close).toHaveBeenCalledTimes(1);
});
it("keeps the custom controls usable when the initial state query fails", async () => {
  desktop.isMaximized.mockRejectedValueOnce(new Error("denied"));
  await render();
  expect(host.querySelector('[role="alert"]')?.textContent).toContain(
    "Window state unavailable",
  );
  await act(() => button("Minimize").click());
  expect(desktop.minimize).toHaveBeenCalledTimes(1);
  await act(() => button("Close window").click());
  expect(desktop.close).toHaveBeenCalledTimes(1);
});

it("reports a rejected window action and keeps the custom controls", async () => {
  desktop.minimize.mockRejectedValue(new Error("denied"));
  await render();
  await act(() => button("Minimize").click());
  expect(host.querySelector('[role="alert"]')?.textContent).toContain(
    "Window action unavailable",
  );
  expect(button("Maximize")).toBeTruthy();
});

it("leaves keyboard input with the active dialog", async () => {
  await render();
  const dialog = document.createElement("dialog");
  dialog.open = true;
  host.append(dialog);
  await key("F10");
  await key("q", { ctrlKey: true });
  expect(host.querySelector("details")?.open).toBe(false);
  expect(desktop.close).not.toHaveBeenCalled();
  dialog.remove();
  await key("F10");
  expect(host.querySelector("details")?.open).toBe(true);
});
