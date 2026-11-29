# Behavioural defaults

- **Status:** Proposed. Values marked _Decided_ are settled; values marked _Proposed_ need review.
- **Date:** 2026-11-29
- **Changes need:** review

## What this is

Behavioural defaults are what the app does before anyone changes a setting. Most people never change most settings, so the defaults **are** the product for them. Defaults are also where security and privacy are won or lost: a safe option that is off by default protects nobody.

This document lists each default with its reason. The settings UI that exposes them is described in [information architecture](information-architecture.md#settings-structure).

## Principles for choosing defaults

1. Choose the safest option that still lets ordinary terminal work proceed without friction.
2. Follow GNOME and established Linux terminal conventions unless a security invariant says otherwise.
3. Prefer reversible behaviour; ask before anything irreversible.
4. Explain every security- or privacy-relevant default where it can be changed.
5. No dark patterns: never pre-select consent, never re-enable a setting the user turned off.
6. Never change a default silently in an update; note it in the release notes, and migrate existing settings explicitly.

## Appearance

| Behaviour      | Default                                                                                      | Why                                                                    | Status  |
| -------------- | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ------- |
| Theme          | System: follows the OS, with manual Light and Dark                                           | Native; both themes are equals                                         | Decided |
| Reduced motion | Follows the OS preference                                                                    | Accessibility                                                          | Decided |
| UI font        | System UI font                                                                               | Native                                                                 | Decided |
| Terminal font  | GNOME's monospace font                                                                       | Native; the user already chose it                                      | Decided |
| Font picker    | Recommends Nerd Fonts, installed ones first; Mono variants for the terminal and literal data | Nerd Font glyphs suit prompts and TUIs; Mono keeps icons one cell wide | Decided |
| Window         | 900×620; minimum 420×380; custom title bar                                                   | `tauri.conf.json`                                                      | Decided |

## Sessions

| Behaviour                      | Default                                                                                  | Why                                           | Status   |
| ------------------------------ | ---------------------------------------------------------------------------------------- | --------------------------------------------- | -------- |
| First launch                   | One terminal tab: the user's login shell, native profile, home folder                    | Start working immediately                     | Proposed |
| Later launches                 | Restore layout and permitted history, not processes; restored history marked as not live | Never imply a dead process survived           | Decided  |
| New session's authority        | Native, shown neutrally as "Native"                                                      | Ordinary shells run with the user's authority | Decided  |
| Restricted backend unavailable | The session does not start; the reason is shown; no fallback                             | Fail closed                                   | Decided  |
| New tab's directory            | The focused session's launch directory when known, otherwise home                        | Convenience without trusting unverified data  | Proposed |
| Closing with a running program | Ask first, naming the program                                                            | Prevent lost work                             | Proposed |
| Session exits                  | Keep the pane with "Exited _n_" when the exit is non-zero; close it on exit 0            | Failures stay visible                         | Proposed |

## Terminal input and output

| Behaviour                             | Default                                                                                                         | Why                                           | Status                                        |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------- | --------------------------------------------- | --------------------------------------------- |
| Scrollback                            | 10,000 lines per session, always bounded                                                                        | Memory limits                                 | Proposed                                      |
| Clipboard                             | Changes only on an explicit copy; selection fills the primary selection                                         | Explicit intent; Linux convention             | Proposed                                      |
| Paste                                 | Bracketed paste when the program enables it; otherwise warn before pasting multiple lines or control characters | Multiline paste safety                        | Proposed                                      |
| Clipboard access by programs (OSC 52) | Reading denied; writing asks for consent                                                                        | Programs must not read the clipboard silently | Decided default deny; consent design proposed |
| Links (OSC 8 and detected URLs)       | Ctrl+click after showing the destination; only http and https open directly                                     | User-mediated, validated links                | Decided; scheme list proposed                 |
| Titles set by programs (OSC 0/2)      | Shown in the tab, sanitised, length-limited and marked as reported; never used in trusted UI                    | Process text is untrusted                     | Decided                                       |
| Terminal queries                      | Answer only implemented capabilities; no sensitive host data                                                    | Information disclosure                        | Decided                                       |
| Image file or shared-memory transfers | Denied unless authorised                                                                                        | No arbitrary host reads                       | Decided                                       |
| Bell                                  | Visual mark on the tab; no sound                                                                                | Calm                                          | Proposed                                      |
| Cursor                                | Block; blinking follows GNOME's cursor-blink setting                                                            | Native                                        | Proposed                                      |

## Shell integration and command records

| Behaviour           | Default                                                                                | Why                                   | Status                          |
| ------------------- | -------------------------------------------------------------------------------------- | ------------------------------------- | ------------------------------- |
| Shell hooks         | Not installed; offered once with an explanation; the terminal works fully without them | Opt-in; no surprises in shell startup | Decided opt-in; prompt proposed |
| Command blocks      | Shown only where boundaries are reliable                                               | No fabricated boundaries              | Decided                         |
| Exit code on blocks | Shown only for known failures                                                          | Success is quiet                      | Decided                         |
| Copy contents       | Directory, timestamp with time zone, command and output; exit code only on failure     | Useful context by default             | Decided                         |

## Data and privacy

| Behaviour                 | Default                                                                                          | Why                             | Status                                          |
| ------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------- | ----------------------------------------------- |
| Telemetry                 | None                                                                                             | Local-first                     | Decided                                         |
| Network                   | None initiated by the app; only actions the user starts, such as SSH or validating an AI account | No unsolicited traffic          | Decided by the production CSP; wording proposed |
| Updates                   | No automatic updates or update checks                                                            | No unsolicited network traffic  | Proposed                                        |
| Session metadata          | Stored locally                                                                                   | Restore and history             | Decided                                         |
| Terminal output on disk   | Not stored by default                                                                            | Transcripts can contain secrets | Proposed                                        |
| Command history retention | 30 days, adjustable, deletable at any time                                                       | Useful history without hoarding | Proposed                                        |
| Sensitive sessions        | Available per tab: nothing stored                                                                | Some work should leave no trace | Decided                                         |
| Exports                   | Redaction preview; sensitive sessions excluded by default                                        | Avoid leaking secrets           | Decided                                         |
| Credentials               | System keyring; never shown again after entry                                                    | No plaintext secrets            | Decided                                         |

## AI

| Behaviour                      | Default                                                        | Why          | Status   |
| ------------------------------ | -------------------------------------------------------------- | ------------ | -------- |
| AI accounts                    | None configured; no AI features active until the user adds one | Opt-in       | Proposed |
| Sending terminal content to AI | Never without an explicit preview and consent                  | User control | Decided  |

## Accessibility

| Behaviour      | Default                                                         | Why                  | Status                   |
| -------------- | --------------------------------------------------------------- | -------------------- | ------------------------ |
| Keyboard focus | Always visible                                                  | WCAG 2.4.7           | Decided                  |
| Text scaling   | Follows GNOME's text scaling factor where WebKitGTK supports it | Native accessibility | Proposed; verify support |

## Open questions

- Scrollback length and history retention values: confirm with memory measurements.
- Should exit 0 close a pane, or should every exit leave it open, as some terminals do?
- The consent design for OSC 52 writes: per session, per program, or per request?
