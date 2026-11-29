# Information architecture

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review; owner sign-off for new top-level places or renamed objects
- **Used by:** [Navigation and workflow architecture](navigation-and-workflows.md)

## What this is

Information architecture (IA) defines what exists in the product, what each thing is called, how things are grouped and where they live on screen. It is the map that navigation runs on. Navigation is how you move across the map; IA is the map itself.

## Current state

The objects are defined across many requirements, but not as one model:

- sessions and processes ([#19], [#84]);
- command records [#262];
- workspaces [#113] and profiles [#253];
- baselines and change sets ([#283], [#284]);
- graphs ([#97], [#112]) and policy decisions [#87];
- the inspector [#106];
- settings (DEV-005 [#227]) and AI accounts ([#2], [#6], [#374]).

There is no glossary and no rule for where a new feature's UI belongs. DEV-004 [#226] sets one constraint: no permanent IDE-style activity bar.

## Object model

```text
Window
└── Workspace: layout, open tabs, workspace settings              [#113]
    ├── Tab: one place
    │   ├── Terminal layout ── Panes ── Session (one per pane)    [#102]
    │   ├── Change review                                         [#111], M6
    │   ├── File, editor, or diff and merge view                  [#370]–[#372], M6
    │   ├── Commit graph                                          [#373], M6
    │   ├── Architecture or execution graph                       [#97], [#112], M7–M8
    │   └── Settings
    └── Side panels, opened on demand
        ├── Files (left)                                          [#370]
        └── Inspector (right)                                     [#106]

Session, started from a Profile (program, arguments, directory, environment, authority)   [#253], [#267]
├── Transport: local PTY, system SSH, container, ...                [#341]
├── Authority: native, restricted, agent or remote                  [#205]
└── Processes ── Command records: text, launch directory, start and end, exit, output range   [#262]

Repository ── Baseline ── Change set ── Hunks                       [#283], [#284]
Policy decision ── Session, Command                                 [#87]
AI account (API key or subscription) ── Agent profile               [#2], [#6], [#374], [#278]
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
| Block          | How a command record appears in the terminal [#231]                                                 | A pane                                                     |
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

| Section          | Scope     | Examples                                                                    | Source                         |
| ---------------- | --------- | --------------------------------------------------------------------------- | ------------------------------ |
| Appearance       | App       | Theme, fonts, density, reduced motion                                       | DEV-005 [#227]                 |
| Terminal         | App       | Scrollback, cursor, bell, paste warnings, clipboard access, links           | [#250], [#251], [#269], [#270] |
| Profiles         | App       | Shells, SSH connections, agent profiles                                     | [#253], [#343], [#278]         |
| Keyboard         | App       | Shortcuts and their conflicts                                               | [#249]                         |
| Security         | App       | Restricted backends, enforcement status                                     | M4                             |
| AI accounts      | App       | API keys and subscriptions                                                  | [#2], [#6], [#374]             |
| Privacy and data | App       | History retention, sensitive sessions, export redaction, delete stored data | [#131], [#133], [#274]         |
| Workspace        | Workspace | Folder, layout, workspace profiles                                          | [#134]                         |

Credentials are never stored with settings [#132]. Settings live under the application ID chosen in [visual identity](visual-identity.md#application-id-decide-soon).

## Hierarchy inside a terminal tab

- **Terminal content comes first,** then command records, then metadata. Records and metadata never push terminal content around.
- **Command blocks appear only where boundaries are reliable** [#262]. Elsewhere the terminal behaves as a plain terminal.
- **Output range:** a command record points into the output; the output stays the authoritative text.

## Open questions

- Is a workspace tied to one folder? Proposed: a folder is optional, so a workspace without one still works.
- Settings as a tab or as a separate window? Proposed: a tab, because the app has one window until FR-U18 [#115].
- Do agent sessions get their own tab type or stay terminal tabs with an Agent badge? Proposed: terminal tabs with a badge, decided with ADR-024 [#241].

[#2]: https://github.com/xavieryeo/lets-see/issues/2
[#6]: https://github.com/xavieryeo/lets-see/issues/6
[#19]: https://github.com/xavieryeo/lets-see/issues/19
[#84]: https://github.com/xavieryeo/lets-see/issues/84
[#87]: https://github.com/xavieryeo/lets-see/issues/87
[#97]: https://github.com/xavieryeo/lets-see/issues/97
[#102]: https://github.com/xavieryeo/lets-see/issues/102
[#106]: https://github.com/xavieryeo/lets-see/issues/106
[#111]: https://github.com/xavieryeo/lets-see/issues/111
[#112]: https://github.com/xavieryeo/lets-see/issues/112
[#113]: https://github.com/xavieryeo/lets-see/issues/113
[#115]: https://github.com/xavieryeo/lets-see/issues/115
[#131]: https://github.com/xavieryeo/lets-see/issues/131
[#132]: https://github.com/xavieryeo/lets-see/issues/132
[#133]: https://github.com/xavieryeo/lets-see/issues/133
[#134]: https://github.com/xavieryeo/lets-see/issues/134
[#205]: https://github.com/xavieryeo/lets-see/issues/205
[#226]: https://github.com/xavieryeo/lets-see/issues/226
[#227]: https://github.com/xavieryeo/lets-see/issues/227
[#231]: https://github.com/xavieryeo/lets-see/issues/231
[#241]: https://github.com/xavieryeo/lets-see/issues/241
[#249]: https://github.com/xavieryeo/lets-see/issues/249
[#250]: https://github.com/xavieryeo/lets-see/issues/250
[#251]: https://github.com/xavieryeo/lets-see/issues/251
[#253]: https://github.com/xavieryeo/lets-see/issues/253
[#262]: https://github.com/xavieryeo/lets-see/issues/262
[#267]: https://github.com/xavieryeo/lets-see/issues/267
[#269]: https://github.com/xavieryeo/lets-see/issues/269
[#270]: https://github.com/xavieryeo/lets-see/issues/270
[#274]: https://github.com/xavieryeo/lets-see/issues/274
[#278]: https://github.com/xavieryeo/lets-see/issues/278
[#283]: https://github.com/xavieryeo/lets-see/issues/283
[#284]: https://github.com/xavieryeo/lets-see/issues/284
[#341]: https://github.com/xavieryeo/lets-see/issues/341
[#343]: https://github.com/xavieryeo/lets-see/issues/343
[#370]: https://github.com/xavieryeo/lets-see/issues/370
[#372]: https://github.com/xavieryeo/lets-see/issues/372
[#373]: https://github.com/xavieryeo/lets-see/issues/373
[#374]: https://github.com/xavieryeo/lets-see/issues/374
