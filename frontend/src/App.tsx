import { useState } from "react";

import { getCurrentWindow } from "@tauri-apps/api/window";
import { isTauri } from "@tauri-apps/api/core";
import logoUrl from "../../docs/design/seehow.svg?no-inline";
import { Button } from "./controls";
import { Showcase } from "./Showcase";
import { themes, useTheme, type Theme } from "./theme";
import { WindowBar } from "./WindowBar";

const desktop = isTauri() ? getCurrentWindow() : null;

export function App() {
  const [checked, setChecked] = useState(false);

  const [theme, setTheme] = useTheme();

  return (
    <div className={desktop ? "desktop-shell" : undefined}>
      {desktop && <WindowBar desktop={desktop} />}
      <div className="window-content">
        <main className="welcome">
          <img className="brand" src={logoUrl} alt="" />
          <h1>SeeHow</h1>
          <p className="intro">A terminal-first engineering workbench.</p>
          <label className="theme-picker">
            Theme
            <select
              value={theme}
              onChange={(event) => setTheme(event.target.value as Theme)}
            >
              {themes.map((option) => (
                <option key={option} value={option}>
                  {option[0].toUpperCase() + option.slice(1)}
                </option>
              ))}
            </select>
          </label>
          <section className="check" aria-labelledby="check-title">
            <h2 id="check-title">First interaction</h2>
            <p>
              Verify that the interface responds to a local action. No native
              command, network request or agent is involved.
            </p>
            <Button
              variant="primary"
              onClick={() => setChecked((value) => !value)}
            >
              {checked ? "Reset check" : "Run UI check"}
            </Button>
            <p className="result" role="status">
              {checked ? "UI interaction confirmed." : "Ready to test."}
            </p>
          </section>
          {import.meta.env.DEV && <Showcase />}
          <footer>Local prototype · Agent execution not implemented</footer>
        </main>
      </div>
    </div>
  );
}
