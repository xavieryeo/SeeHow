# Information architecture

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review; owner sign-off for new top-level places or renamed objects
- **Used by:** [Navigation and workflow architecture](navigation-and-workflows.md)

## What this is

Information architecture (IA) defines what exists in the product, what each thing is called, how things are grouped and where they live on screen. It is the map that navigation runs on. Navigation is how you move across the map; IA is the map itself.

## Current state

The objects are defined across many requirements, but not as one model:

- sessions and processes;
- command records;
- workspaces and profiles;
- baselines and change sets;
- graphs and policy decisions;
- the inspector;
- settings and AI accounts.

There is no glossary and no rule for where a new feature's UI belongs.

## Object model

```text
Window
└── Workspace: layout, open tabs, workspace settings
    ├── Tab: one place
    │   ├── Terminal layout ── Panes ── Session (one per pane)
    │   ├── Change review                                         M6
    │   ├── File, editor, or diff and merge view                  M6
    │   ├── Commit graph                                          M6
    │   ├── Architecture or execution graph                       M7–M8
    │   └── Settings
    └── Side panels, opened on demand
        ├── Files (left)
        └── Inspector (right)

Session, started from a Profile (program, arguments, directory, environment, authority)
├── Transport: local PTY, system SSH, container, ...
├── Authority: native, restricted, agent or remote
└── Processes ── Command records: text, launch directory, start and end, exit, output range

Repository ── Baseline ── Change set ── Hunks
Policy decision ── Session, Command
AI account (API key or subscription) ── Agent profile
```

## Glossary

Use these words consistently in the UI, documentation, issues and, where practical, code.

| Term           | Meaning                                                                                             | Not to be confused with                                    |
| -------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Workspace      | A set of tabs, layout and settings for one area of work, often one project folder                   | A Git repository; a workspace may contain several, or none |
| Tab            | A top-level place in a workspace: a terminal layout or a tool view                                  | A pane                                                     |
| Pane           | A region of a terminal tab that shows one session                                                   | A window or a side panel                                   |
| Session        | One terminal connection with its own program, transport and authority                               | A tab; one tab can hold several sessions in panes          |
| Profile        | A saved recipe for starting a session                                                               | A theme or a user account                                  |
| Command        | One recognised execution in a session                                                               | Any line of output                                         |
| Command record | What is known about a command: text, launch directory, times, exit status, output range, provenance | The output itself                                          |
| Block          | How a command record appears in the terminal                                                        | A pane                                                     |
| Authority      | What a session may do, and what enforces it                                                         | A user role                                                |
| Inspector      | The side panel showing details of the focused item                                                  | A separate window                                          |
| Baseline       | The recorded repository state before a run                                                          | A commit                                                   |
| Change set     | The differences between a baseline and a later state                                                | A commit or a branch                                       |
| Agent session  | A session running an external AI agent (M5)                                                         | The native agent runtime (M9)                              |
| AI account     | A provider API key or a subscription sign-in                                                        | The user's system account                                  |

## Placement rule

When a new feature needs UI, place it like this:

1. **A place where you work opens as a tab:** a terminal layout, change review, commit graph or settings.
2. **Details about the focused item open in the inspector:** a command's record, a session's authority and enforcement, a policy decision.
3. **Navigation within a workspace goes in the left side panel,** closed by default. The file tree is the first example.
4. **Status of the focused session goes in the status bar.**
5. **Transient actions use overlays:** the command palette, menus, dialogs, search.
6. **Only four things are permanent:** the title bar, the tab strip, the terminal area and the status bar.

## Window regions

```text
+----------------------------------------------------------------------+
| Title bar: menu · workspace and tab title · window controls          |
+----------------------------------------------------------------------+
| Tab strip: tabs, with authority badges on terminal tabs · new tab    |
+--------+----------------------------------------------+--------------+
| Files  | Panes (terminal sessions) or a tool view     | Inspector    |
| (opt.) |                                              | (optional)   |
+--------+----------------------------------------------+--------------+
| Status bar: session · directory if known · profile · authority       |
+----------------------------------------------------------------------+
```

## Settings structure

| Section          | Scope     | Examples                                                                    |
| ---------------- | --------- | --------------------------------------------------------------------------- |
| Appearance       | App       | Theme, fonts, density, reduced motion                                       |
| Terminal         | App       | Scrollback, cursor, bell, paste warnings, clipboard access, links           |
| Profiles         | App       | Shells, SSH connections, agent profiles                                     |
| Keyboard         | App       | Shortcuts and their conflicts                                               |
| Security         | App       | Restricted backends, enforcement status                                     |
| AI accounts      | App       | API keys and subscriptions                                                  |
| Privacy and data | App       | History retention, sensitive sessions, export redaction, delete stored data |
| Workspace        | Workspace | Folder, layout, workspace profiles                                          |

Credentials are never stored with settings. Settings live under the application ID chosen in [visual identity](visual-identity.md#application-id-decide-soon).

## Hierarchy inside a terminal tab

- **Terminal content comes first,** then command records, then metadata. Records and metadata never push terminal content around.
- **Command blocks appear only where boundaries are reliable.** Elsewhere the terminal behaves as a plain terminal.
- **Output range:** a command record points into the output; the output stays the authoritative text.

## Open questions

- Is a workspace tied to one folder? Proposed: a folder is optional, so a workspace without one still works.
- Settings as a tab or as a separate window? Proposed: a tab, because the app has one window.
- Do agent sessions get their own tab type or stay terminal tabs with an Agent badge? Proposed: terminal tabs with a badge.
