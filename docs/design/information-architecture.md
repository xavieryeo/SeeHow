# Information architecture

## What this is

Information architecture (IA) defines what exists in the product, what each thing is called, how things are grouped and where they live on screen. It is the map that [navigation](navigation-and-workflows.md) runs on. Navigation is how you move across the map; IA is the map itself.

## Object model

```text
Window
└── Tab
    └── Pane ── Session

Session: program, launch directory, environment
├── Transport: local PTY
├── Authority: native
└── Processes: the shell and its foreground program
```

## Glossary

Use these words consistently in the UI, documentation, issues and, where practical, code.

| Term      | Meaning                                                               | Not to be confused with |
| --------- | --------------------------------------------------------------------- | ----------------------- |
| Tab       | A top-level place in the window                                       | A pane                  |
| Pane      | The region of a tab that shows a session                              | A window                |
| Session   | One terminal connection with its own program, transport and authority | A tab                   |
| Authority | What a session may do, and what enforces it                           | A user role             |

## Placement rule

When a feature needs UI, place it like this:

1. **A place where you work opens as a tab.**
2. **Status of the focused session goes in the status bar.**
3. **Transient actions use overlays:** menus and dialogs.

## Window regions

```text
+----------------------------------------------------------------------+
| Title bar: menu · title · window controls                            |
+----------------------------------------------------------------------+
| Tab strip: the terminal tab, with its authority badge                |
+----------------------------------------------------------------------+
| Pane (terminal session)                                              |
|                                                                      |
+----------------------------------------------------------------------+
| Status bar: session and its state · directory if known · authority   |
+----------------------------------------------------------------------+
```

## Hierarchy inside a terminal tab

Terminal content comes first, then metadata. Metadata never pushes terminal content around.
