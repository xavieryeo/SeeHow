# Design guardrails

## What this is

Design guardrails are the rules a design must never break, each paired with the check that enforces it. They come from the [design philosophy](design-philosophy.md), the security invariants and the accessibility requirements. Principles guide judgement; guardrails do not depend on judgement. A guardrail is only useful if a test, a lint rule or a named review step can catch a violation before merge.

Guardrails are not preferences. "Use the accent for primary actions" is design language. "Never show a security state the backend has not reported" is a guardrail.

## Guardrails

**Enforcement** says how each rule is checked: an automated test (_test_), a lint or scan in CI (_scan_), or the UI review checklist below (_review_).

| ID   | Rule                                                                                                                                                                                            | Enforcement                                                                                     | Source                                                                             |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| G-01 | **Truthful security state.** Authority is shown only from typed backend state. When that state is missing, the UI shows "unknown".                                                              | Test: status components render "unknown" without backend data; review                           |                                                                                    |
| G-02 | **Process text is contained.** Terminal output, program titles and shell metadata are rendered as text, never HTML. They are marked as reported in the UI and never appear in approval dialogs. | Scan: no `dangerouslySetInnerHTML` or `innerHTML` in `frontend/src`; test with hostile fixtures |                                                                                    |
| G-03 | **No colour-only meaning.** Status, authority and provenance always pair colour with an icon, text or shape.                                                                                    | Review: greyscale screenshot check                                                              | WCAG 1.4.1                                                                         |
| G-04 | **Contrast in both themes.** Text at least 4.5:1 (3:1 for large text); focus indicators, borders and other UI components at least 3:1.                                                          | Test: contrast check over the declared token pairs and default terminal palettes in CI          | WCAG 1.4.3, 1.4.11                                                                 |
| G-05 | **Tokens only.** No raw colours, font families or durations outside the token definitions.                                                                                                      | Scan: CSS outside `:root` theme blocks has no hex or `rgb()` values                             | [Design system](design-system.md)                                                  |
| G-06 | **Visible focus, no traps.** Every interactive element shows focus and is not hidden by sticky headers or bars. Overlays and the terminal pane can always be left by keyboard.                  | Test: component keyboard tests; review                                                          | WCAG 2.1.2, 2.4.7, 2.4.11                                                          |
| G-07 | **The terminal keeps its keys.** No default app shortcut uses plain Ctrl+_key_, Alt+_key_ or function keys while the pane has focus.                                                            | Test: shortcut table checked against a list of reserved combinations                            | [Navigation](navigation-and-workflows.md#focus-model)                              |
| G-08 | **No delay in the typing path.** No layout shift or synchronous work between a key press and the PTY write. Output never blocks input.                                                          | Test: latency and flood tests; review                                                           |                                                                                    |
| G-09 | **Mock data is labelled.** Placeholder and demo values are visibly marked and cannot appear in production builds.                                                                               | Test: the production build has no showcase or demo data; review                                 |                                                                                    |
| G-10 | **Explicit, specific consent.** No pre-selected choices for clipboard access. Approvals name the exact operation.                                                                               | Review; test for approval content                                                               |                                                                                    |
| G-11 | **No safety words without a mechanism.** UI copy avoids "secure", "safe" and "protected" unless it names the verified mechanism.                                                                | Scan: copy check on UI strings; review                                                          |                                                                                    |
| G-12 | **Reduced motion respected.** Every duration comes from a token, and tokens are zero under reduced motion.                                                                                      | Scan (with G-05); test                                                                          | [Design language](design-language.md#motion)                                       |
| G-13 | **Minimum target size.** Pointer targets are at least 24×24 CSS px.                                                                                                                             | Review; test where practical                                                                    | WCAG 2.5.8                                                                         |
| G-14 | **No silent loss of work.** Closing running programs is confirmed, and the confirmation names the consequence.                                                                                  | Test; review                                                                                    |                                                                                    |
| G-15 | **Both themes ship together.** Every visual change includes Light and Dark evidence and updated baselines.                                                                                      | Visual regression check in CI                                                                   | [Visual regression testing](visual-regression-testing.md)                          |
| G-16 | **No UI dependency without a decision.** Component libraries, icon sets and fonts are recorded in the design-system implementation notes after a licence check.                                 | Review                                                                                          | [Design-system implementation notes](../architecture/adr/ADR-011-design-system.md) |
| G-17 | **No remote content in the main WebView.** No remote fonts, images or scripts.                                                                                                                  | Test: production CSP                                                                            |                                                                                    |
| G-18 | **Evidence from the target.** Design and accessibility evidence for acceptance comes from WebKitGTK on Ubuntu 26.04 LTS. Other browsers are supplementary.                                      | Review                                                                                          | [ADR-014](../architecture/adr/ADR-014-platform-support.md)                         |

## UI review checklist

Copy this into pull requests that change the UI.

- [ ] Screenshots in Light and Dark at the default window size, taken in WebKitGTK on Ubuntu 26.04 LTS (G-15, G-18)
- [ ] Nothing on screen claims more than the backend reported; missing data shows "unknown" (G-01)
- [ ] No text from a process or program appears as trusted UI (G-02)
- [ ] Meaning survives a greyscale screenshot (G-03)
- [ ] New colours are tokens, with contrast results (G-04, G-05)
- [ ] Keyboard path tested, including leaving the new UI and returning focus (G-06)
- [ ] No new shortcut takes a key the terminal needs (G-07)
- [ ] Destructive actions confirm and name the consequence (G-14)
- [ ] New dependencies recorded in the design-system implementation notes (G-16)

## Exceptions

A pull request that cannot meet a guardrail states which one, why, and when the exception ends. The owner approves it, and a tracking issue is opened. Exceptions to G-01, G-02 and G-17 are not granted; those protect the security invariants.

## How the checks are built

The tests and scans are Node tests that read source files, like `tests/security.test.mjs`, with no new dependencies.
