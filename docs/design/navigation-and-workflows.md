# Navigation and workflow architecture

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review; shortcut changes need conflict testing [#249]
- **Builds on:** [Information architecture](information-architecture.md)

## What this is

Navigation architecture is how people move through the [information architecture](information-architecture.md): the focus model, keyboard and pointer conventions, and shortcuts. Workflow architecture is how they complete end-to-end tasks across places: the steps, states, feedback and failure handling. The IA defines what exists; this document defines how you get there and get work done.

## Current state

- **DEV-002 [#224]:** F10 opens the app menu; Tab and Shift+Tab move between items; Escape closes the menu or dialog; Ctrl+Q quits.
- **DEV-003 ([PR #314]):** keys for tabs (arrows, Home, End) and dialogs (Escape returns focus to the trigger).
- **[#231]:** selection-mode keys: Shift+click selects a range, Escape exits, Ctrl+A selects all blocks, Ctrl+Shift+C copies.
- **DEV-004 [#226]:** plans tabs, toggling panels and keyboard-operable splitters.
- **Missing:** a global keyboard model, focus regions, a shortcut conflict policy and the end-to-end workflows.

**Conflicts in what exists today.** These matter once terminal panes exist (M1):

- **F10** opens the app menu, but htop and Midnight Commander use F10 to quit.
- **Ctrl+Q** quits the app, but terminals use it for flow control (XON), Emacs for quoted insert, and several editors bind it.

GNOME Terminal handles this by making the menu key optional and using Ctrl+Shift+Q.

## Focus model

- **The terminal owns the keyboard** whenever a pane has focus. Keys go to the program unless they match an app shortcut.
- **App shortcuts use combinations terminal programs rarely need:** Ctrl+Shift+_key_, Ctrl+Page Up/Down and Ctrl+comma. Plain Ctrl+_key_, Alt+_key_ and function keys go to the program while a pane has focus.
- **Escape** belongs to the program. The app handles it only while one of its own overlays is open, or in command-block selection mode [#231].
- **Focus regions:** title bar, tab strip, files panel, panes, inspector and status bar.
  - From a pane, reach the other regions with their shortcuts or the command palette.
  - Outside panes, F6 and Shift+F6 cycle between regions.
- **Leaving a pane by keyboard** is always possible through an app shortcut. There are no keyboard traps (WCAG 2.1.2).
- **Focus returns** to the element that opened an overlay when it closes (ADR-011 notes).

## Proposed shortcuts

Each needs a conflict check against bash/readline, zsh, fish, Vim and Neovim, Emacs in a terminal, tmux, htop, Midnight Commander and less before it becomes a default [#249]. Every shortcut can be changed in Settings › Keyboard.

| Action                  | Proposed                                         | Precedent                        | Known conflicts to check                              |
| ----------------------- | ------------------------------------------------ | -------------------------------- | ----------------------------------------------------- |
| Copy, paste             | Ctrl+Shift+C, Ctrl+Shift+V                       | Linux terminals                  | —                                                     |
| Find in terminal        | Ctrl+Shift+F                                     | GNOME Terminal                   | —                                                     |
| Command palette         | Ctrl+Shift+P                                     | Editors                          | —                                                     |
| New tab, close tab      | Ctrl+Shift+T, Ctrl+Shift+W                       | GNOME Terminal                   | —                                                     |
| Next, previous tab      | Ctrl+Page Down, Ctrl+Page Up                     | GNOME Terminal                   | Vim uses these for its own tabs                       |
| Go to tab 1–9           | Alt+1 … Alt+9                                    | GNOME Terminal                   | Readline numeric arguments; irssi and WeeChat windows |
| Split right, split down | Ctrl+Shift+E, Ctrl+Shift+O                       | Terminator                       | —                                                     |
| Move between panes      | Alt+Shift+Arrow                                  | —                                | Check TUIs that bind modified arrows                  |
| Previous, next command  | Ctrl+Shift+Up, Ctrl+Shift+Down                   | Command marks in other terminals | —                                                     |
| Toggle inspector        | Ctrl+Shift+I                                     | —                                | —                                                     |
| Settings                | Ctrl+comma                                       | GNOME HIG                        | —                                                     |
| App menu                | F10 only outside panes; the Menu button anywhere | GNOME                            | htop and Midnight Commander use F10                   |
| Quit                    | Ctrl+Shift+Q (replacing Ctrl+Q from M1)          | GNOME Terminal                   | Ctrl+Q is flow control and an editor key              |

## Pointer conventions

- **Selection.** Click and drag selects text; double-click selects a word; triple-click selects a line.
- **Primary selection.** Selected text goes to the primary selection, so middle-click pastes it, following the Linux convention. The clipboard changes only on an explicit copy [#251].
- **Links.** Ctrl+click opens a link after showing its destination [#270].
- **Command blocks.** Hover reveals a block's checkbox; clicking it enters selection mode [#231].
- **Context menus.** Right-click opens a context menu with the same actions as the keyboard (for a command: copy command, output or both [#231]).
- **Mouse reporting.** When a program enables it, clicks go to the program; Shift overrides this to select text [#256].

## Workflows

Each workflow lists its milestone, steps, feedback and failure handling. These are the flows design reviews and acceptance tests should walk through.

### W1. Start working (M1, then M3 restore)

1. Launch. **M1:** one terminal tab with the default native profile in the home folder. **M3:** the saved layout is restored, and restored history is marked as not live ([#129], [#200]).
2. The status bar shows the session, its authority ("Native") and readiness.
3. Type. Nothing else needs to happen first.

**Failure:** if the shell cannot start, the pane says why and offers **Edit profile** and **Retry**. It never falls back to a different shell silently.

### W2. Organise sessions (M3)

- **New:** new tab, or split right or down; the new session starts in the focused session's launch directory when known, otherwise in the home folder.
- **Move:** move between panes and tabs with the keyboard or pointer; resize with the splitter, which arrow keys also move when it is focused.
- **Close:** closing a tab or pane with a running foreground program asks first, naming the program [#198].

### W3. Share commands with their context (M2)

Covered in detail by [#231] and AC-16 [#304].

1. Select command blocks with the pointer or keyboard (Ctrl+Shift+Up/Down, then Space).
2. A live plain-text preview shows exactly what will be copied, in execution order.
3. Copy. The preview's toggles control whether the directory, timestamp and exit code are included.

**Fallback:** where command boundaries are unknown, ordinary text selection still works.

### W4. Investigate a failed command (M2, inspector at M4)

1. A failed command shows an error marker and its exit code in the block gutter.
2. Open its record in the inspector: command text, launch directory, start and end, exit status and each value's provenance.
3. From there: copy the command, copy the output, or open a new tab in its directory.

The app never reruns a command by itself.

### W5. Connect to a remote host (M1 with system SSH, M3 with profiles)

- **Typed `ssh` in a native shell:** the session stays "Native". The app cannot verify the remote side, so it does not claim it.
- **A managed SSH profile [#343]:** the tab shows "Remote · _host_". Host-key prompts and failures appear in the pane [#351]. When the connection drops, the session shows "Disconnected", with **Reconnect** and **Close**.

### W6. Run an agent in a restricted session (M4, M5)

1. Choose an agent profile. Before launch, a summary shows the backend and its restrictions (filesystem, network, credentials).
2. Launch. The tab shows "Agent · _name_" and the restrictions.
3. **Failure:** if the backend is unavailable, the session does not start, the reason is shown, and there is no unrestricted fallback ([#146], [#214]).

### W7. Review changes after a run (M6)

1. When an agent session starts in a repository, a baseline is recorded [#283].
2. After the run, the status bar offers **Review changes**, which opens a change review tab.
3. The user's own earlier edits are shown apart from the run's changes; uncertain attribution is labelled [#286].
4. Accept or revert hunks. Each action previews its effect and asks for confirmation; unrelated edits are never touched [#287].

### W8. Add an AI account (M5)

1. Open Settings › AI accounts and choose **Add API key** or **Sign in with a subscription**.
2. Paste the key. Paste is always allowed (WCAG 3.3.8).
3. The key is validated with a minimal request and the result shown. After entry it is never displayed again [#6].
4. Subscriptions use the vendor's supported route, for example signing in inside the vendor's own CLI [#374].

## Open questions

- Should F10 open the app menu when a pane has focus, as a setting that defaults to off?
- Should Alt+1…9 be a default at all, given the conflicts with readline and chat clients?
- Command palette scope: actions only, or also tabs, profiles and recent commands?

[#6]: https://github.com/xavieryeo/lets-see/issues/6
[#129]: https://github.com/xavieryeo/lets-see/issues/129
[#146]: https://github.com/xavieryeo/lets-see/issues/146
[#198]: https://github.com/xavieryeo/lets-see/issues/198
[#200]: https://github.com/xavieryeo/lets-see/issues/200
[#214]: https://github.com/xavieryeo/lets-see/issues/214
[#224]: https://github.com/xavieryeo/lets-see/issues/224
[#226]: https://github.com/xavieryeo/lets-see/issues/226
[#231]: https://github.com/xavieryeo/lets-see/issues/231
[#249]: https://github.com/xavieryeo/lets-see/issues/249
[#251]: https://github.com/xavieryeo/lets-see/issues/251
[#256]: https://github.com/xavieryeo/lets-see/issues/256
[#270]: https://github.com/xavieryeo/lets-see/issues/270
[#283]: https://github.com/xavieryeo/lets-see/issues/283
[#286]: https://github.com/xavieryeo/lets-see/issues/286
[#287]: https://github.com/xavieryeo/lets-see/issues/287
[#304]: https://github.com/xavieryeo/lets-see/issues/304
[#343]: https://github.com/xavieryeo/lets-see/issues/343
[#351]: https://github.com/xavieryeo/lets-see/issues/351
[#374]: https://github.com/xavieryeo/lets-see/issues/374
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
