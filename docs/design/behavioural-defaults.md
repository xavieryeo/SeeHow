# Behavioural defaults

- **Status:** Proposed. Values marked _Decided_ come from accepted issues; values marked _Proposed_ need review.
- **Date:** 2026-11-29
- **Changes need:** review; changing a decided default needs its source issue updated first

## What this is

Behavioural defaults are what the app does before anyone changes a setting. Most people never change most settings, so the defaults **are** the product for them. Defaults are also where security and privacy are won or lost: a safe option that is off by default protects nobody.

This document lists each default with its reason and source. The settings UI that exposes them is described in [information architecture](information-architecture.md#settings-structure).

## Principles for choosing defaults

1. Choose the safest option that still lets ordinary terminal work proceed without friction.
2. Follow GNOME and established Linux terminal conventions unless a security invariant says otherwise.
3. Prefer reversible behaviour; ask before anything irreversible.
4. Explain every security- or privacy-relevant default where it can be changed.
5. No dark patterns: never pre-select consent, never re-enable a setting the user turned off.
6. Never change a default silently in an update; note it in the release notes, and migrate existing settings explicitly (NFR-20 [#189]).

## Appearance

| Behaviour      | Default                                            | Why                               | Status              |
| -------------- | -------------------------------------------------- | --------------------------------- | ------------------- |
| Theme          | System: follows the OS, with manual Light and Dark | Native; both themes are equals    | Decided ([PR #314]) |
| Reduced motion | Follows the OS preference                          | Accessibility                     | Decided ([PR #314]) |
| UI font        | System UI font                                     | Native                            | Decided ([PR #314]) |
| Terminal font  | GNOME's monospace font setting                     | Native; the user already chose it | Proposed            |
| Window         | 900×620; minimum 420×380; custom title bar         | `tauri.conf.json`, DEV-002        | Decided ([#224])    |

## Sessions

| Behaviour                      | Default                                                                                  | Why                                           | Status                          |
| ------------------------------ | ---------------------------------------------------------------------------------------- | --------------------------------------------- | ------------------------------- |
| First launch                   | One terminal tab: the user's login shell, native profile, home folder                    | Start working immediately                     | Proposed ([#253])               |
| Later launches                 | Restore layout and permitted history, not processes; restored history marked as not live | Never imply a dead process survived           | Decided ([#129], [#200])        |
| New session's authority        | Native, shown neutrally as "Native"                                                      | Ordinary shells run with the user's authority | Decided ([#205], [#267])        |
| Restricted backend unavailable | The session does not start; the reason is shown; no fallback                             | Fail closed                                   | Decided ([#69], [#146], [#214]) |
| New tab's directory            | The focused session's launch directory when known, otherwise home                        | Convenience without trusting unverified data  | Proposed                        |
| Closing with a running program | Ask first, naming the program                                                            | Prevent lost work                             | Proposed ([#198])               |
| Session exits                  | Keep the pane with "Exited _n_" when the exit is non-zero; close it on exit 0            | Failures stay visible                         | Proposed                        |

## Terminal input and output

| Behaviour                             | Default                                                                                                         | Why                                           | Status                                                 |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------- | --------------------------------------------- | ------------------------------------------------------ |
| Scrollback                            | 10,000 lines per session, always bounded                                                                        | Memory limits                                 | Proposed ([#250], [#273])                              |
| Clipboard                             | Changes only on an explicit copy; selection fills the primary selection                                         | Explicit intent; Linux convention             | Proposed ([#251])                                      |
| Paste                                 | Bracketed paste when the program enables it; otherwise warn before pasting multiple lines or control characters | Multiline paste safety                        | Proposed ([#251])                                      |
| Clipboard access by programs (OSC 52) | Reading denied; writing asks for consent                                                                        | Programs must not read the clipboard silently | Decided default deny ([#269]); consent design proposed |
| Links (OSC 8 and detected URLs)       | Ctrl+click after showing the destination; only http and https open directly                                     | User-mediated, validated links                | Decided ([#270]); scheme list proposed                 |
| Titles set by programs (OSC 0/2)      | Shown in the tab, sanitised, length-limited and marked as reported; never used in trusted UI                    | Process text is untrusted                     | Decided ([#334])                                       |
| Terminal queries                      | Answer only implemented capabilities; no sensitive host data                                                    | Information disclosure                        | Decided ([#337])                                       |
| Image file or shared-memory transfers | Denied unless authorised                                                                                        | No arbitrary host reads                       | Decided ([#239], [#340])                               |
| Bell                                  | Visual mark on the tab; no sound                                                                                | Calm                                          | Proposed                                               |
| Cursor                                | Block; blinking follows GNOME's cursor-blink setting                                                            | Native                                        | Proposed                                               |

## Shell integration and command records

| Behaviour           | Default                                                                                | Why                                   | Status                                   |
| ------------------- | -------------------------------------------------------------------------------------- | ------------------------------------- | ---------------------------------------- |
| Shell hooks         | Not installed; offered once with an explanation; the terminal works fully without them | Opt-in; no surprises in shell startup | Decided opt-in ([#258]); prompt proposed |
| Command blocks      | Shown only where boundaries are reliable                                               | No fabricated boundaries              | Decided ([#231], [#262])                 |
| Exit code on blocks | Shown only for known failures                                                          | Success is quiet                      | Decided ([#231])                         |
| Copy contents       | Directory, timestamp with time zone, command and output; exit code only on failure     | Useful context by default             | Decided ([#231])                         |

## Data and privacy

| Behaviour                 | Default                                                                                          | Why                             | Status                                                     |
| ------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------- | ---------------------------------------------------------- |
| Telemetry                 | None                                                                                             | Local-first                     | Decided ([#179])                                           |
| Network                   | None initiated by the app; only actions the user starts, such as SSH or validating an AI account | No unsolicited traffic          | Decided by the production CSP and [#179]; wording proposed |
| Updates                   | No automatic updates or update checks                                                            | No unsolicited network traffic  | Proposed                                                   |
| Session metadata          | Stored locally                                                                                   | Restore and history             | Decided ([#128])                                           |
| Terminal output on disk   | Not stored by default                                                                            | Transcripts can contain secrets | Proposed ([#180], [#274])                                  |
| Command history retention | 30 days, adjustable, deletable at any time                                                       | Useful history without hoarding | Proposed ([#131], [#133])                                  |
| Sensitive sessions        | Available per tab: nothing stored                                                                | Some work should leave no trace | Decided ([#274])                                           |
| Exports                   | Redaction preview; sensitive sessions excluded by default                                        | Avoid leaking secrets           | Decided ([#90], [#274])                                    |
| Credentials               | System keyring; never shown again after entry                                                    | No plaintext secrets            | Decided ([#6], [#132])                                     |

## AI

| Behaviour                      | Default                                                        | Why          | Status                  |
| ------------------------------ | -------------------------------------------------------------- | ------------ | ----------------------- |
| AI accounts                    | None configured; no AI features active until the user adds one | Opt-in       | Proposed ([#2], [#374]) |
| Sending terminal content to AI | Never without an explicit preview and consent                  | User control | Decided ([#280])        |

## Accessibility

| Behaviour      | Default                                                         | Why                  | Status                   |
| -------------- | --------------------------------------------------------------- | -------------------- | ------------------------ |
| Keyboard focus | Always visible                                                  | WCAG 2.4.7           | Decided ([#182])         |
| Text scaling   | Follows GNOME's text scaling factor where WebKitGTK supports it | Native accessibility | Proposed; verify support |

## Open questions

- Scrollback length and history retention values: confirm with memory measurements (NFR-18 [#187]).
- Should exit 0 close a pane, or should every exit leave it open, as some terminals do?
- The consent design for OSC 52 writes: per session, per program, or per request?

[#2]: https://github.com/xavieryeo/lets-see/issues/2
[#6]: https://github.com/xavieryeo/lets-see/issues/6
[#69]: https://github.com/xavieryeo/lets-see/issues/69
[#90]: https://github.com/xavieryeo/lets-see/issues/90
[#128]: https://github.com/xavieryeo/lets-see/issues/128
[#129]: https://github.com/xavieryeo/lets-see/issues/129
[#131]: https://github.com/xavieryeo/lets-see/issues/131
[#132]: https://github.com/xavieryeo/lets-see/issues/132
[#133]: https://github.com/xavieryeo/lets-see/issues/133
[#146]: https://github.com/xavieryeo/lets-see/issues/146
[#179]: https://github.com/xavieryeo/lets-see/issues/179
[#180]: https://github.com/xavieryeo/lets-see/issues/180
[#182]: https://github.com/xavieryeo/lets-see/issues/182
[#187]: https://github.com/xavieryeo/lets-see/issues/187
[#189]: https://github.com/xavieryeo/lets-see/issues/189
[#198]: https://github.com/xavieryeo/lets-see/issues/198
[#200]: https://github.com/xavieryeo/lets-see/issues/200
[#205]: https://github.com/xavieryeo/lets-see/issues/205
[#214]: https://github.com/xavieryeo/lets-see/issues/214
[#224]: https://github.com/xavieryeo/lets-see/issues/224
[#231]: https://github.com/xavieryeo/lets-see/issues/231
[#239]: https://github.com/xavieryeo/lets-see/issues/239
[#250]: https://github.com/xavieryeo/lets-see/issues/250
[#251]: https://github.com/xavieryeo/lets-see/issues/251
[#253]: https://github.com/xavieryeo/lets-see/issues/253
[#258]: https://github.com/xavieryeo/lets-see/issues/258
[#262]: https://github.com/xavieryeo/lets-see/issues/262
[#267]: https://github.com/xavieryeo/lets-see/issues/267
[#269]: https://github.com/xavieryeo/lets-see/issues/269
[#270]: https://github.com/xavieryeo/lets-see/issues/270
[#273]: https://github.com/xavieryeo/lets-see/issues/273
[#274]: https://github.com/xavieryeo/lets-see/issues/274
[#280]: https://github.com/xavieryeo/lets-see/issues/280
[#334]: https://github.com/xavieryeo/lets-see/issues/334
[#337]: https://github.com/xavieryeo/lets-see/issues/337
[#340]: https://github.com/xavieryeo/lets-see/issues/340
[#374]: https://github.com/xavieryeo/lets-see/issues/374
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
