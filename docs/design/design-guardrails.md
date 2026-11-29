# Design guardrails

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** owner sign-off to add, weaken or remove a guardrail
- **Derived from:** [Design philosophy](design-philosophy.md), the security invariants (SI-01 to SI-16) and NFR-13 [#182]

## What this is

Design guardrails are the rules a design must never break, each paired with the check that enforces it. Principles guide judgement; guardrails do not depend on judgement. A guardrail is only useful if a test, a lint rule or a named review step can catch a violation before merge.

Guardrails are not preferences. "Use the accent for primary actions" is design language. "Never show a security state the backend has not reported" is a guardrail.

## Current state

- **Partly enforced:**
  - the production CSP test (`tests/security.test.mjs`) keeps remote content out of the WebView (G-19);
  - [PR #314] zeroes motion under reduced motion (G-14);
  - the smoke test in PR #314 checks contrast of the welcome screen and title bar in both themes, and the keyboard focus outline, in WebKitGTK (G-04).
- **Written down but not enforced in UI code:** most of the rest, as security invariants and NFRs.

## Guardrails

**Enforcement** says how each rule is checked: an automated test (_test_), a lint or scan in CI (_scan_), or the UI review checklist below (_review_). **Status** is _Exists_, _Partial_ or _To build_.

| ID   | Rule                                                                                                                                                                                                            | Enforcement                                                                                     | Status                                              | Source                                                        |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | --------------------------------------------------- | ------------------------------------------------------------- |
| G-01 | **Truthful security state.** Authority and enforcement are shown only from typed backend state. When that state is missing, the UI shows "unknown".                                                             | Test: status components render "unknown" without backend data; review                           | To build                                            | SI-15 [#154], [#275]                                          |
| G-02 | **Process text is contained.** Terminal output, program titles, shell metadata and agent messages are rendered as text, never HTML. They are marked as reported in chrome and never appear in approval dialogs. | Scan: no `dangerouslySetInnerHTML` or `innerHTML` in `frontend/src`; test with hostile fixtures | To build                                            | [#268], [#271], [#334]                                        |
| G-03 | **No colour-only meaning.** Status, authority, provenance and diffs always pair colour with an icon, text or shape.                                                                                             | Review: greyscale screenshot check                                                              | To build                                            | WCAG 1.4.1, [#182]                                            |
| G-04 | **Contrast in both themes.** Text at least 4.5:1 (3:1 for large text); focus indicators, borders and other UI components at least 3:1.                                                                          | Test: contrast check over the declared token pairs in CI                                        | Partial (measured by hand in PR #314)               | WCAG 1.4.3, 1.4.11, [#182]                                    |
| G-05 | **Tokens only.** No raw colours, font families or durations outside the token definitions.                                                                                                                      | Scan: CSS outside `:root` theme blocks has no hex or `rgb()` values                             | To build                                            | [Design system](design-system.md)                             |
| G-06 | **Visible focus, no traps.** Every interactive element shows focus and is not hidden by sticky chrome. Overlays and terminal panes can always be left by keyboard.                                              | Test: component keyboard tests; review                                                          | Partial (PR #314 tests)                             | WCAG 2.1.2, 2.4.7, 2.4.11                                     |
| G-07 | **The terminal keeps its keys.** No default app shortcut uses plain Ctrl+_key_, Alt+_key_ or function keys while a pane has focus, unless a documented conflict decision allows it.                             | Test: shortcut table checked against a list of reserved combinations                            | To build                                            | [#249], [Navigation](navigation-and-workflows.md#focus-model) |
| G-08 | **Nothing in the typing path.** No animation, layout shift or synchronous work between a key press and the PTY write. Output never blocks input.                                                                | Test: latency and flood tests; review                                                           | To build                                            | NFR-02 [#171], NFR-05 [#174]                                  |
| G-09 | **Mock data is labelled.** Placeholder and demo values are visibly marked and cannot appear in production builds.                                                                                               | Test: the production build has no showcase or demo data; review                                 | Partial (PR #314 gates the showcase to development) | DEV-004 [#226]                                                |
| G-10 | **No silent fallback.** If a requested restricted mode is unavailable, the UI says so and the session does not start.                                                                                           | Test                                                                                            | To build                                            | SI-07 [#146], SAC-08 [#214]                                   |
| G-11 | **Explicit, specific consent.** No pre-selected choices for clipboard access, sharing with AI, network access or persistence. Approvals name the exact operation.                                               | Review; test for approval content                                                               | To build                                            | SI-09 [#148], SI-16 [#155], [#280]                            |
| G-12 | **Inferred is not verified.** Graphs and analysis distinguish verified, reported, inferred and unknown, both visually and in words.                                                                             | Test: graph legend and edge styles; review                                                      | To build                                            | [#97], [#112], [#339]                                         |
| G-13 | **No safety words without a mechanism.** UI copy avoids "secure", "safe" and "protected" unless it names the verified mechanism.                                                                                | Scan: copy check on UI strings; review                                                          | To build                                            | SI-15 [#154]                                                  |
| G-14 | **Reduced motion respected.** Every duration comes from a token, and tokens are zero under reduced motion.                                                                                                      | Scan (with G-05); test                                                                          | Partial (PR #314)                                   | [Design language](design-language.md#motion)                  |
| G-15 | **Minimum target size.** Pointer targets are at least 24×24 CSS px.                                                                                                                                             | Review; test where practical                                                                    | To build                                            | WCAG 2.5.8                                                    |
| G-16 | **No silent loss of work.** Discarding edits, closing running programs or reverting changes is reversible or confirmed, and the confirmation names the consequence.                                             | Test; review                                                                                    | To build                                            | [#286], [#287], [#370]                                        |
| G-17 | **Both themes ship together.** Every visual change includes Light and Dark evidence and updated baselines.                                                                                                      | Visual regression check in CI                                                                   | To build                                            | [Visual regression testing](visual-regression-testing.md)     |
| G-18 | **No UI dependency without a decision.** Component libraries, icon sets and fonts are recorded in the ADR-011 notes after a licence check.                                                                      | Review                                                                                          | Exists (process)                                    | ADR-011 [#165]                                                |
| G-19 | **No remote content in the main WebView.** No remote fonts, images or scripts. HTML produced by agents or analyzers opens outside the main WebView.                                                             | Test: production CSP                                                                            | Exists (CSP test); partial for generated HTML       | [#271], ADR-031 [#375]                                        |
| G-20 | **Evidence from the target.** Design and accessibility evidence for acceptance comes from WebKitGTK on Ubuntu 26.04 LTS. Other browsers are supplementary.                                                      | Review                                                                                          | To build                                            | ADR-014 [#168]                                                |

## UI review checklist

Copy this into pull requests that change the UI.

- [ ] Screenshots in Light and Dark at the default window size, taken in WebKitGTK on Ubuntu 26.04 LTS (G-17, G-20)
- [ ] Nothing on screen claims more than the backend reported; missing data shows "unknown" (G-01)
- [ ] No text from a process, program or agent appears as trusted UI (G-02)
- [ ] Meaning survives a greyscale screenshot (G-03)
- [ ] New colours are tokens, with contrast results (G-04, G-05)
- [ ] Keyboard path tested, including leaving the new UI and returning focus (G-06)
- [ ] No new shortcut takes a key the terminal needs (G-07)
- [ ] Destructive actions confirm and name the consequence (G-16)
- [ ] New dependencies recorded in the ADR-011 notes (G-18)

## Exceptions

A pull request that cannot meet a guardrail states which one, why, and when the exception ends. The owner approves it, and a tracking issue is opened. Exceptions to G-01, G-02, G-10 and G-19 are not granted; those protect the security invariants.

## Building the checks

The checks marked _To build_ fit the existing test style: Node tests that read source files, like `tests/security.test.mjs`, with no new dependencies. Suggested order:

1. G-02 and G-05: source scans.
2. G-04: contrast over token pairs.
3. G-07: the shortcut table, once shortcuts exist (M1).
4. G-17: with the visual regression baselines.

[#97]: https://github.com/xavieryeo/lets-see/issues/97
[#112]: https://github.com/xavieryeo/lets-see/issues/112
[#146]: https://github.com/xavieryeo/lets-see/issues/146
[#148]: https://github.com/xavieryeo/lets-see/issues/148
[#154]: https://github.com/xavieryeo/lets-see/issues/154
[#155]: https://github.com/xavieryeo/lets-see/issues/155
[#165]: https://github.com/xavieryeo/lets-see/issues/165
[#168]: https://github.com/xavieryeo/lets-see/issues/168
[#171]: https://github.com/xavieryeo/lets-see/issues/171
[#174]: https://github.com/xavieryeo/lets-see/issues/174
[#182]: https://github.com/xavieryeo/lets-see/issues/182
[#214]: https://github.com/xavieryeo/lets-see/issues/214
[#226]: https://github.com/xavieryeo/lets-see/issues/226
[#249]: https://github.com/xavieryeo/lets-see/issues/249
[#268]: https://github.com/xavieryeo/lets-see/issues/268
[#271]: https://github.com/xavieryeo/lets-see/issues/271
[#275]: https://github.com/xavieryeo/lets-see/issues/275
[#280]: https://github.com/xavieryeo/lets-see/issues/280
[#286]: https://github.com/xavieryeo/lets-see/issues/286
[#287]: https://github.com/xavieryeo/lets-see/issues/287
[#334]: https://github.com/xavieryeo/lets-see/issues/334
[#339]: https://github.com/xavieryeo/lets-see/issues/339
[#370]: https://github.com/xavieryeo/lets-see/issues/370
[#375]: https://github.com/xavieryeo/lets-see/issues/375
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
