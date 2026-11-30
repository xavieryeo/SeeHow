import { useRef, useState } from "react";
import {
  Button,
  IconButton,
  Switch,
  Tabs,
  TextField,
  Tooltip,
} from "../src/controls";
import { ThemePicker } from "../src/ThemePicker";

export function Showcase() {
  const [name, setName] = useState("");
  const [showError, setShowError] = useState(false);
  const [enabled, setEnabled] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const opener = useRef<HTMLButtonElement>(null);

  return (
    <section className="check showcase" aria-labelledby="showcase-title">
      <h1 id="showcase-title">Component showcase</h1>
      <ThemePicker />
      <Tabs
        label="Component examples"
        items={[
          {
            label: "Controls",
            content: (
              <>
                <form
                  className="control-stack"
                  onSubmit={(event) => {
                    event.preventDefault();
                    setShowError(!name.trim());
                  }}
                >
                  <TextField
                    label="Workspace name"
                    value={name}
                    onChange={(event) => {
                      setName(event.target.value);
                      setShowError(false);
                    }}
                    error={showError ? "Enter a workspace name." : undefined}
                  />
                  <div className="control-row">
                    <Button variant="primary" type="submit">
                      Validate
                    </Button>
                    <IconButton
                      label="Clear workspace name"
                      onClick={() => {
                        setName("");
                        setShowError(false);
                      }}
                    >
                      ×
                    </IconButton>
                  </div>
                </form>
                <Switch
                  label="Show details"
                  checked={enabled}
                  onChange={(event) => setEnabled(event.target.checked)}
                />
                {enabled && <p>Workspace details are visible.</p>}
              </>
            ),
          },
          {
            label: "Overlays and states",
            content: (
              <div className="control-row">
                <Button
                  ref={opener}
                  onClick={() => dialog.current?.showModal()}
                >
                  Open dialog
                </Button>
                <Tooltip
                  label="Help"
                  text="Press Escape to dismiss this tip."
                />
                <Button disabled>Disabled</Button>
                <Button loading>Loading…</Button>
              </div>
            ),
          },
        ]}
      />
      <dialog
        ref={dialog}
        aria-labelledby="preview-dialog-title"
        onClose={() => opener.current?.focus()}
      >
        <h2 id="preview-dialog-title">Example dialog</h2>
        <p>Press Escape or choose Done to return to the trigger.</p>
        <form method="dialog">
          <Button variant="primary" type="submit" autoFocus>
            Done
          </Button>
        </form>
      </dialog>
    </section>
  );
}
