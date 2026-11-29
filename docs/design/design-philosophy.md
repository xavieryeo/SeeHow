# Design philosophy

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** owner sign-off

## What this is

A design philosophy is the small set of beliefs every design decision is tested against, ranked so that it can settle disagreements. It is the most stable design document: features and styles change; principles should not.

It answers **why** a design is right, not **how** it looks. It is not a style guide (that is the [design language](design-language.md)), a feature list (that is the backlog) or a mood (that is the [creative direction](creative-direction.md)).

## Why lets-see needs one

lets-see combines three things that usually pull in different directions:

- a terminal, which should disappear so programs can work as they do anywhere else;
- execution security, which must be visible, or people will assume protection they do not have;
- inspection tools (command records, change review, graphs), which can easily grow into an IDE.

The backlog already contains strong principles, but they are spread across the terminal-first direction, the security invariants and the non-functional requirements. Without one ranked statement, each feature will pull the interface toward its own needs.

## Principles

The order matters: when two principles conflict, the higher one wins.

### 1. The terminal comes first

The terminal is the product's primary surface, not one panel among many. Chrome is thin and quiet. Anything else appears when asked for and goes away when dismissed. In the terminal, correctness and key-press latency come before polish: no styling or effect may delay the echo of a key press. A frame waits only when correctness requires it, for example while a program holds output for a synchronized update. This does not override legibility, accessibility or truthful status (principles 2, 3 and 8).

- **We will:** open into a terminal; keep the terminal the largest region; let full-screen programs look as they do in any good terminal; measure key-press-to-echo latency on the reference hardware against a terminal budget tighter than the general 100 ms UI target.
- **We won't:** force command-block rendering into full-screen programs.

### 2. Show only what is true

Every state on screen comes from a real source, and "unknown" is a first-class state. The UI never shows a security status the backend has not reported, never advertises a terminal capability that has not been verified, and labels demo or placeholder values as such.

- **Example:** the status bar shows a working directory only when the shell reported it at launch, marks it as reported, and says "unknown" otherwise.

### 3. Make authority visible

People must be able to tell at a glance what a session can do and who enforces it: native (the user's own permissions), restricted, agent or remote. Text that comes from processes (output, window titles, shell metadata, agent messages) never looks like trusted application UI.

### 4. Evidence before conclusion

Inspection views show where each fact came from and how certain it is: verified by the runtime, reported by a shell or program, or inferred by analysis. Graphs never present inferred links as observed ones.

### 5. Keyboard-complete, pointer-friendly

Every action works from the keyboard; the pointer makes things faster but is never required. App shortcuts never take keys that terminal programs need unless the user chooses that.

### 6. Calm under load

High output, many sessions or a slow backend never freeze typing, scrolling or resizing. The UI stays quiet: no motion or colour without meaning, and notifications only for things that need attention.

### 7. Depth on demand

Core work needs no inspector. Detail is one step away: the inspector, a command's record, the change review. This is progressive disclosure, not hidden features: every capability can be found from the menu or the command palette.

### 8. Accessible by default

Target WCAG 2.2 AA where it applies to WebView content: visible focus everywhere, no colour-only meaning, sufficient contrast in both themes, reduced motion respected. Accessibility is part of done, not a later pass.

### 9. Native and local

Behave like a good citizen of GNOME on Wayland: follow system fonts, theme and motion preferences and platform conventions. No telemetry and no network activity the user did not start.

## Resolving conflicts: worked examples

| Situation                                                | Principles in tension | Decision                                                          |
| -------------------------------------------------------- | --------------------- | ----------------------------------------------------------------- |
| A smooth animation on the status bar when output arrives | 6 vs aesthetics       | No. Nothing animates in response to terminal output.              |
| Hide "unknown" segments to make the status bar tidier    | 2 vs 6                | Keep them. "Unknown" is information. Shorten the label instead.   |
| Show an agent's reported working directory prominently   | 2, 3                  | Show it, marked "reported by agent", never styled as verified.    |
| Default shortcut on Alt+Arrow for moving between panes   | 5                     | No. Shells and TUIs use Alt combinations. Choose another binding. |
| Open the change review automatically after an agent run  | 1, 7                  | No. Offer it in the status bar; the user opens it.                |
| A security dialog that quotes the program's window title | 3                     | Never quote process-reported text in approval dialogs.            |

## How to use this in reviews

- A UI pull request names the principle behind any trade-off it makes.
- Reviewers ask two questions of every screen: _Does anything here claim more than we know?_ and _Could a terminal program have produced the text that looks trusted?_
- The [design guardrails](design-guardrails.md) turn the most important principles into checks.

## Open questions

- Should principle 1 also hold for the M6 workspace tools? Proposed: yes. They open as tabs or panels the user asks for and never replace the terminal at startup.
