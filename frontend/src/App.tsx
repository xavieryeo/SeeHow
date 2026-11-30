import { useState } from "react";

import { getCurrentWindow } from "@tauri-apps/api/window";
import { isTauri } from "@tauri-apps/api/core";
import logoUrl from "../../docs/design/seehow.svg?no-inline";
import { Button } from "./controls";
import { ThemePicker } from "./ThemePicker";
import { WindowBar } from "./WindowBar";

const desktop = isTauri() ? getCurrentWindow() : null;

export function App() {
  const [checked, setChecked] = useState(false);

  return (
    <div className={desktop ? "desktop-shell" : undefined}>
      <link rel="icon" type="image/svg+xml" href={logoUrl} />
      {desktop && <WindowBar desktop={desktop} />}
      <div className="window-content">
        <main className="welcome">
          <img className="brand" src={logoUrl} alt="" />
          <h1>SeeHow</h1>
          <p className="intro">A terminal-first engineering workbench.</p>
          <ThemePicker />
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
          <footer>Local prototype · Agent execution not implemented</footer>
        </main>
      </div>
    </div>
  );
}
