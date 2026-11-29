# Design philosophy

The order matters: when two principles conflict, the higher one wins.

### 1. The terminal comes first

The terminal is the product's primary surface, not one panel among many. Anything else appears when asked for and goes away when dismissed. In the terminal, correctness and key-press latency come before polish: no styling or effect may delay the echo of a key press. A frame waits only when correctness requires it, for example while a program holds output for a synchronized update. This does not override legibility, accessibility or truthful status (principles 2, 3 and 6).

- **Example:** open into a terminal; keep the terminal the largest region; let full-screen programs look as they do in any good terminal; measure key-press-to-echo latency on the reference hardware against a terminal budget tighter than the general 100 ms UI target.

### 2. Show only what is true

Every state on screen comes from a real source, and "unknown" is a first-class state. The UI never shows a security status the backend has not reported, never advertises a terminal capability that has not been verified, and labels demo or placeholder values as such.

- **Example:** the status bar shows a working directory only when the shell reported it, marks it as reported, and says "unknown" otherwise.

### 3. Make authority visible

People must be able to tell at a glance what a session can do. A native session runs with the user's own permissions, and the app says so. Text that comes from processes (output, window titles, shell metadata) never looks like trusted application UI.

### 4. Keyboard-complete, pointer-friendly

Every action works from the keyboard; the pointer makes things faster but is never required. App shortcuts never take keys that terminal programs need.

### 5. Calm under load

High output or a slow backend never freezes typing, scrolling or resizing. The UI stays quiet: no motion or colour without meaning, and notifications only for things that need attention.

### 6. Native and local

Follow system fonts, theme and motion preferences and platform conventions. No telemetry and no network activity the user did not start.

## Resolving conflicts: worked examples

| Situation                                                 | Principles in tension | Decision                                                                                                    |
| --------------------------------------------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------- |
| A smooth animation on the status bar when output arrives  | 5 vs aesthetics       | No. Nothing animates in response to terminal output.                                                        |
| Hide "unknown" segments to make the status bar tidier     | 2 vs 5                | Keep them. "Unknown" is information. Shorten the label instead.                                             |
| F10 opens the app menu, as in GNOME apps                  | 4 vs 6                | Not while the terminal has focus: htop and Midnight Commander use F10. The Menu button works from anywhere. |
| A clipboard-access prompt that quotes the program's title | 3                     | Never quote process-reported text in approval dialogs.                                                      |

## How to use this in reviews

- A UI pull request names the principle behind any trade-off it makes.
- Reviewers ask two questions of every screen: _Does anything here claim more than we know?_ and _Could a terminal program have produced the text that looks trusted?_
- The [design guardrails](design-guardrails.md) turn the most important principles into checks.
