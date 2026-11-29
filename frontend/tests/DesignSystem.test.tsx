import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { App } from "../src/App";
import { Showcase } from "../src/Showcase";

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  container = document.createElement("div");
  document.body.append(container);
  root = createRoot(container);
});

afterEach(async () => {
  await act(async () => root.unmount());
  container.remove();
  vi.unstubAllGlobals();
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: false });
});

it("follows system appearance until explicitly overridden", async () => {
  const preference = Object.assign(new EventTarget(), { matches: true });
  vi.stubGlobal(
    "matchMedia",
    vi.fn(() => preference),
  );
  await act(async () => root.render(<App />));
  expect(document.documentElement.dataset.theme).toBe("dark");

  const select = container.querySelector("select")!;
  async function selectTheme(value: string) {
    await act(async () => {
      select.value = value;
      select.dispatchEvent(new Event("change", { bubbles: true }));
    });
  }

  await selectTheme("light");
  await act(async () => preference.dispatchEvent(new Event("change")));
  expect(document.documentElement.dataset.theme).toBe("light");
  await selectTheme("system");
  expect(document.documentElement.dataset.theme).toBe("dark");

  preference.matches = false;
  await act(async () => preference.dispatchEvent(new Event("change")));
  expect(document.documentElement.dataset.theme).toBe("light");
});

it("links field errors, toggles the switch and exposes disabled and busy states", async () => {
  await act(async () => root.render(<Showcase />));
  const name = container.querySelector<HTMLInputElement>('input[type="text"]')!;
  await act(async () =>
    container
      .querySelector("form")!
      .dispatchEvent(new Event("submit", { bubbles: true, cancelable: true })),
  );
  expect(name.getAttribute("aria-invalid")).toBe("true");
  expect(
    document.getElementById(name.getAttribute("aria-describedby")!)
      ?.textContent,
  ).toBe("Enter a workspace name.");
  await act(async () =>
    container.querySelector<HTMLButtonElement>(".icon-button")!.click(),
  );
  expect(name.hasAttribute("aria-invalid")).toBe(false);

  const toggle = container.querySelector<HTMLInputElement>('[role="switch"]')!;
  await act(async () => toggle.click());
  expect(toggle.checked).toBe(true);
  expect(container.textContent).toContain("Workspace details are visible.");

  const [first, second] =
    container.querySelectorAll<HTMLButtonElement>('[role="tab"]');
  first.focus();
  await act(async () =>
    first.dispatchEvent(
      new KeyboardEvent("keydown", {
        key: "ArrowRight",
        bubbles: true,
      }),
    ),
  );
  expect(document.activeElement).toBe(second);
  expect(second.getAttribute("aria-selected")).toBe("true");
  const busy =
    container.querySelector<HTMLButtonElement>('[aria-busy="true"]')!;
  expect(busy.disabled).toBe(true);
  expect(container.querySelectorAll("button:disabled")).toHaveLength(2);
});

it("opens the showcase dialog and returns focus when it closes", async () => {
  await act(async () => root.render(<Showcase />));
  const second =
    container.querySelectorAll<HTMLButtonElement>('[role="tab"]')[1];
  await act(async () => second.click());
  const dialog = container.querySelector("dialog")!;
  const open = vi.fn();
  dialog.showModal = open;
  const trigger = [...container.querySelectorAll("button")].find(
    (button) => button.textContent === "Open dialog",
  )!;
  await act(async () => trigger.click());
  expect(open).toHaveBeenCalledOnce();
  await act(async () => dialog.dispatchEvent(new Event("close")));
  expect(document.activeElement).toBe(trigger);
});
