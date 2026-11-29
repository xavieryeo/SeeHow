# Navigation and workflow architecture

## What this is

Navigation architecture is how people move through the [information architecture](information-architecture.md): the focus model, keyboard and pointer conventions, and shortcuts. Workflow architecture is how they complete end-to-end tasks: the steps, states, feedback and failure handling. The IA defines what exists; this document defines how you get there and get work done.

## Focus model

- **The terminal owns the keyboard** whenever the pane has focus. Keys go to the program unless they match an app shortcut.
- **App shortcuts use Ctrl+Shift+_key_.** Plain Ctrl+_key_, Alt+_key_ and function keys go to the program while the pane has focus.
- **Escape** belongs to the program. The app handles it only while one of its own overlays is open.
- **Focus regions:** title bar, tab strip, pane and status bar. Outside the pane, F6 and Shift+F6 cycle between regions.
- **Leaving the pane by keyboard** is always possible through an app shortcut. There are no keyboard traps (WCAG 2.1.2).
- **Focus returns** to the element that opened an overlay when it closes.

## Shortcuts

Every default shortcut is checked for conflicts against bash/readline, zsh, fish, Vim and Neovim, Emacs in a terminal, tmux, htop, Midnight Commander and less.

| Action      | Shortcut                                       | Precedent       |
| ----------- | ---------------------------------------------- | --------------- |
| Copy, paste | Ctrl+Shift+C, Ctrl+Shift+V                     | Linux terminals |
| App menu    | F10 outside the pane; the Menu button anywhere | GNOME           |
| Quit        | Ctrl+Shift+Q                                   | GNOME Terminal  |

- **F10** opens the app menu only outside the pane, because htop and Midnight Commander use F10 to quit.
- **Quit** is Ctrl+Shift+Q, because Ctrl+Q is flow control (XON) in terminals, quoted insert in Emacs, and bound by several editors.

## Pointer conventions

- **Selection.** Click and drag selects text; double-click selects a word; triple-click selects a line.
- **Primary selection.** Selected text goes to the primary selection, so middle-click pastes it, following the Linux convention. The clipboard changes only on an explicit copy.
- **Links.** Ctrl+click opens a link after showing its destination.
- **Context menus.** Right-click opens a context menu with the same actions as the keyboard.
- **Mouse reporting.** When a program enables it, clicks go to the program; Shift overrides this to select text.

## Workflows

Each workflow lists its steps, feedback and failure handling. These are the flows design reviews and acceptance tests walk through.

### W1. Start working

1. Launch. One terminal tab opens with the user's login shell, native, in the home folder.
2. The status bar shows the session, its authority ("Native") and readiness.
3. Type. Nothing else needs to happen first.

**Failure:** if the shell cannot start, the pane says why and offers **Retry**. It never falls back to a different shell silently.

### W2. Connect to a remote host

Typing `ssh` in the native shell leaves the session "Native". The app cannot verify the remote side, so it does not claim it.

## Open questions

- Which app shortcut leaves the pane, so that keyboard users can reach the Menu button and the other regions?
