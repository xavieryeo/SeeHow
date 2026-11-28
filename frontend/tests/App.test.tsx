import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { App } from "../src/App";

let container: HTMLDivElement;
let root: Root;

beforeEach(async () => {
  // Give each test a fresh welcome screen. act() lets React finish updating it.
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  container = document.createElement("div");
  document.body.append(container);
  root = createRoot(container);
  await act(async () => {
    root.render(<App />);
  });
});

afterEach(async () => {
  // Remove the screen and its state before the next test starts.
  await act(async () => {
    root.unmount();
  });
  container.remove();
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: false });
});

describe("welcome screen", () => {
  it("identifies the application and its current limitations", () => {
    // On launch, the user should see the app name, the limit on running agents,
    // and a status message saying the UI check is ready.
    expect(container.querySelector("h1")?.textContent).toBe("lets-see");
    expect(container.textContent).toContain("Agent execution not implemented");
    expect(container.querySelector('[role="status"]')?.textContent).toBe(
      "Ready to test.",
    );
  });

  it("changes visible state and can reset it", async () => {
    // Click once as a user would. Both the status and the button label should change.
    const button = container.querySelector("button");
    if (!button) throw new Error("Missing UI check button");
    await act(async () => {
      button.click();
    });
    expect(button.textContent).toBe("Reset check");
    expect(container.querySelector('[role="status"]')?.textContent).toBe(
      "UI interaction confirmed.",
    );
    // Click the same button again. The screen should be ready to run another check.
    await act(async () => {
      button.click();
    });
    expect(button.textContent).toBe("Run UI check");
    expect(container.querySelector('[role="status"]')?.textContent).toBe(
      "Ready to test.",
    );
  });
});
