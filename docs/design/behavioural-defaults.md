# Behavioural defaults

## What this is

Behavioural defaults are what the app does before anyone changes a setting. Most people never change most settings, so the defaults **are** the product for them. Defaults are also where security and privacy are won or lost: a safe option that is off by default protects nobody.

This document lists each default with its reason.

## Principles for choosing defaults

1. Choose the safest option that still lets ordinary terminal work proceed without friction.
2. Follow GNOME and established Linux terminal conventions unless a security invariant says otherwise.
3. Prefer reversible behaviour; ask before anything irreversible.
4. No dark patterns: never pre-select consent.

## Appearance

| Behaviour      | Default                                    | Why                               |
| -------------- | ------------------------------------------ | --------------------------------- |
| Theme          | System: follows the OS                     | Native; both themes are equals    |
| Reduced motion | Follows the OS preference                  | Accessibility                     |
| UI font        | System UI font                             | Native                            |
| Terminal font  | GNOME's monospace font                     | Native; the user already chose it |
| Window         | 900×620; minimum 420×380; custom title bar | `tauri.conf.json`                 |

## Sessions

| Behaviour                       | Default                                                                       | Why                                           |
| ------------------------------- | ----------------------------------------------------------------------------- | --------------------------------------------- |
| First launch                    | One terminal tab: the user's login shell, native, home folder                 | Start working immediately                     |
| New session's authority         | Native, shown neutrally as "Native"                                           | Ordinary shells run with the user's authority |
| Quitting with a running program | Ask first, naming the program                                                 | Prevent lost work                             |
| Session exits                   | Keep the pane with "Exited _n_" when the exit is non-zero; close it on exit 0 | Failures stay visible                         |

## Terminal input and output

| Behaviour                             | Default                                                                                                         | Why                                           |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Scrollback                            | 10,000 lines per session, always bounded                                                                        | Memory limits                                 |
| Clipboard                             | Changes only on an explicit copy; selection fills the primary selection                                         | Explicit intent; Linux convention             |
| Paste                                 | Bracketed paste when the program enables it; otherwise warn before pasting multiple lines or control characters | Multiline paste safety                        |
| Clipboard access by programs (OSC 52) | Reading denied; writing asks for consent                                                                        | Programs must not read the clipboard silently |
| Links (OSC 8 and detected URLs)       | Ctrl+click after showing the destination; only http and https open directly                                     | User-mediated, validated links                |
| Titles set by programs (OSC 0/2)      | Shown in the tab, sanitised, length-limited and marked as reported; never used in trusted UI                    | Process text is untrusted                     |
| Terminal queries                      | Answer only implemented capabilities; no sensitive host data                                                    | Information disclosure                        |
| Image file or shared-memory transfers | Denied                                                                                                          | No arbitrary host reads                       |
| Bell                                  | Visual mark on the tab; no sound                                                                                | Calm                                          |
| Cursor                                | Block; blinking follows GNOME's cursor-blink setting                                                            | Native                                        |

## Data and privacy

| Behaviour               | Default                               | Why                             |
| ----------------------- | ------------------------------------- | ------------------------------- |
| Telemetry               | None                                  | Local-first                     |
| Network                 | None initiated by the app             | No unsolicited traffic          |
| Updates                 | No automatic updates or update checks | No unsolicited network traffic  |
| Terminal output on disk | Not stored                            | Transcripts can contain secrets |

## Accessibility

| Behaviour      | Default                                                         | Why                  |
| -------------- | --------------------------------------------------------------- | -------------------- |
| Keyboard focus | Always visible                                                  | WCAG 2.4.7           |
| Text scaling   | Follows GNOME's text scaling factor where WebKitGTK supports it | Native accessibility |

## Open questions

- Scrollback length: confirm 10,000 lines with memory measurements.
- Should exit 0 close the pane, or should every exit leave it open, as some terminals do?
- The consent design for OSC 52 writes: per session, per program, or per request?
