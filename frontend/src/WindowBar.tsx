import { useCallback, useEffect, useRef, useState } from "react";
import type { Window as TauriWindow } from "@tauri-apps/api/window";

type DesktopWindow = Pick<
  TauriWindow,
  | "isMaximized"
  | "setDecorations"
  | "startDragging"
  | "toggleMaximize"
  | "minimize"
  | "close"
>;

export function WindowBar({ desktop }: { desktop: DesktopWindow }) {
  const [titleBar, setTitleBar] = useState<"system" | "custom" | null>(null);
  const [switchingTitleBar, setSwitchingTitleBar] = useState(false);
  const custom = titleBar === "custom";
  const [maximized, setMaximized] = useState(false);
  const [message, setMessage] = useState("");
  const menu = useRef<HTMLDetailsElement>(null);
  const menuButton = useRef<HTMLElement>(null);
  const about = useRef<HTMLDialogElement>(null);
  const closing = useRef(false);
  const dragOrigin = useRef<{ x: number; y: number } | null>(null);

  const request = useRef(0);
  const syncState = useCallback(async () => {
    const current = ++request.current;
    try {
      const value = await desktop.isMaximized();
      if (current === request.current) setMaximized(value);
    } catch {
      if (current === request.current)
        setMessage(
          "Window state unavailable. Use the system title bar from the application menu.",
        );
    }
  }, [desktop]);

  useEffect(() => {
    let active = true;
    async function enableTitleBar() {
      try {
        const value = await desktop.isMaximized();
        if (!active) return;
        setMaximized(value);
        await desktop.setDecorations(false);
        if (active) {
          setTitleBar("custom");
          void syncState();
        }
      } catch {
        if (active) setMessage("Using the system title bar.");
      }
    }
    void enableTitleBar();
    window.addEventListener("resize", syncState);
    window.addEventListener("focus", syncState);
    return () => {
      active = false;
      ++request.current;
      window.removeEventListener("resize", syncState);
      window.removeEventListener("focus", syncState);
    };
  }, [desktop, syncState]);

  async function toggleSize() {
    await desktop.toggleMaximize();
    await syncState();
  }

  function dismissMenu() {
    if (menu.current?.open) {
      menu.current.open = false;
      menuButton.current?.focus();
    }
  }

  async function run(action: () => Promise<void>) {
    try {
      setMessage("");
      await action();
    } catch {
      setMessage(
        "Window action unavailable. Use your desktop’s window controls.",
      );
    }
  }

  const quit = useCallback(async () => {
    if (closing.current) return;
    closing.current = true;
    try {
      await desktop.close();
    } finally {
      closing.current = false;
    }
  }, [desktop]);

  useEffect(() => {
    function shortcut(event: KeyboardEvent) {
      if (
        event.defaultPrevented ||
        event.isComposing ||
        event.altKey ||
        event.metaKey ||
        event.shiftKey ||
        about.current?.open
      )
        return;
      if (event.key === "F10" && !event.ctrlKey && menu.current) {
        event.preventDefault();
        if (event.repeat) return;
        if (menu.current.open) dismissMenu();
        else {
          menu.current.open = true;
          menu.current.querySelector("button")?.focus();
        }
      } else if (event.key === "Escape" && menu.current?.open) {
        event.preventDefault();
        dismissMenu();
      } else if (event.ctrlKey && event.key.toLowerCase() === "q") {
        event.preventDefault();
        if (!event.repeat) void run(quit);
      }
    }
    function outside(event: PointerEvent) {
      if (menu.current && !menu.current.contains(event.target as Node))
        menu.current.open = false;
    }
    window.addEventListener("keydown", shortcut);
    window.addEventListener("pointerdown", outside);
    return () => {
      window.removeEventListener("keydown", shortcut);
      window.removeEventListener("pointerdown", outside);
    };
  }, [quit]);

  return (
    <>
      <header className="window-bar" aria-label="Application controls">
        <details
          ref={menu}
          className="app-menu"
          onBlur={(e) => {
            if (
              e.relatedTarget &&
              !e.currentTarget.contains(e.relatedTarget as Node)
            )
              e.currentTarget.open = false;
          }}
        >
          <summary
            ref={menuButton}
            aria-label="Application menu"
            aria-keyshortcuts="F10"
          >
            Menu
          </summary>
          <div className="menu-items">
            <button
              onClick={() => {
                dismissMenu();
                about.current?.showModal();
              }}
            >
              About lets-see
            </button>
            {titleBar !== null && (
              <button
                disabled={switchingTitleBar}
                onClick={() => {
                  dismissMenu();
                  setSwitchingTitleBar(true);
                  void run(async () => {
                    await desktop.setDecorations(custom);
                    setTitleBar(custom ? "system" : "custom");
                    if (!custom) await syncState();
                  }).finally(() => setSwitchingTitleBar(false));
                }}
              >
                {custom ? "Use system title bar" : "Use custom title bar"}
              </button>
            )}
            <button
              aria-keyshortcuts="Control+Q"
              onClick={() => {
                dismissMenu();
                void run(quit);
              }}
            >
              Quit <kbd>Ctrl+Q</kbd>
            </button>
          </div>
        </details>
        <span
          className="window-title"
          onMouseDown={(e) => {
            if (!custom || e.button !== 0) return;
            // The window manager takes the mouse grab once dragging begins.
            // Leave DOM pointer capture off so WebKit can target the next click.
            e.preventDefault();
            dragOrigin.current = { x: e.clientX, y: e.clientY };
          }}
          onMouseMove={(e) => {
            const start = dragOrigin.current;
            if (!start || e.buttons !== 1) return;
            if (Math.hypot(e.clientX - start.x, e.clientY - start.y) < 4)
              return;
            dragOrigin.current = null;
            void run(() => desktop.startDragging());
          }}
          onMouseUp={() => {
            dragOrigin.current = null;
          }}
          onMouseLeave={() => {
            dragOrigin.current = null;
          }}
          onDoubleClick={() => {
            if (custom) void run(toggleSize);
          }}
        >
          lets-see
        </span>
        {custom && (
          <div className="window-buttons">
            <button
              aria-label="Minimize"
              title="Minimize"
              onClick={() => void run(() => desktop.minimize())}
            >
              −
            </button>
            <button
              aria-label={maximized ? "Restore" : "Maximize"}
              title={maximized ? "Restore" : "Maximize"}
              onClick={() => void run(toggleSize)}
            >
              {maximized ? "❐" : "□"}
            </button>
            <button
              aria-label="Close window"
              title="Close window"
              onClick={() => void run(quit)}
            >
              ×
            </button>
          </div>
        )}
      </header>
      {message && (
        <p className="window-message" role="alert">
          {message}
        </p>
      )}
      <dialog
        ref={about}
        aria-labelledby="about-heading"
        onClose={() => menuButton.current?.focus()}
      >
        <h2 id="about-heading">About lets-see</h2>
        <p>
          A local desktop workbench for developing and inspecting AI agents.
        </p>
        <form method="dialog">
          <button autoFocus>OK</button>
        </form>
      </dialog>
    </>
  );
}
