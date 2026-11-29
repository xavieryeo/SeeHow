# Design guardrails

## Guardrails

**Enforcement** says how each rule is checked: an automated test (_test_), a lint or scan in CI (_scan_), or the UI review checklist below (_review_).

| ID   | Rule                                                                                                                                                                                            | Enforcement                                                                                     | Source                                                                             |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| G-01 | **Truthful security state.** Authority is shown only from typed backend state. When that state is missing, the UI shows "unknown".                                                              | Test: status components render "unknown" without backend data; review                           |                                                                                    |
| G-02 | **Process text is contained.** Terminal output, program titles and shell metadata are rendered as text, never HTML. They are marked as reported in the UI and never appear in approval dialogs. | Scan: no `dangerouslySetInnerHTML` or `innerHTML` in `frontend/src`; test with hostile fixtures |                                                                                    |
| G-03 | **Tokens only.** No raw colours, font families or durations outside the token definitions.                                                                                                      | Scan: CSS outside `:root` theme blocks has no hex or `rgb()` values                             | [Design system](design-system.md)                                                  |
| G-04 | **The terminal keeps its keys.** No default app shortcut uses plain Ctrl+_key_, Alt+_key_ or function keys while the pane has focus.                                                            | Test: shortcut table checked against a list of reserved combinations                            | [Navigation](navigation-and-workflows.md#focus-model)                              |
| G-05 | **No delay in the typing path.** No layout shift or synchronous work between a key press and the PTY write. Output never blocks input.                                                          | Test: latency and flood tests; review                                                           |                                                                                    |
| G-06 | **Mock data is labelled.** Placeholder and demo values are visibly marked and cannot appear in production builds.                                                                               | Test: the production build has no showcase or demo data; review                                 |                                                                                    |
| G-07 | **Explicit, specific consent.** No pre-selected choices for clipboard access. Approvals name the exact operation.                                                                               | Review; test for approval content                                                               |                                                                                    |
| G-08 | **No safety words without a mechanism.** UI copy avoids "secure", "safe" and "protected" unless it names the verified mechanism.                                                                | Scan: copy check on UI strings; review                                                          |                                                                                    |
| G-09 | **No silent loss of work.** Closing running programs is confirmed, and the confirmation names the consequence.                                                                                  | Test; review                                                                                    |                                                                                    |
| G-10 | **Both themes ship together.** Every visual change includes Light and Dark evidence and updated baselines.                                                                                      | Visual regression check in CI                                                                   | [Visual regression testing](visual-regression-testing.md)                          |
| G-11 | **No UI dependency without a decision.** Component libraries, icon sets and fonts are recorded in the design-system implementation notes after a licence check.                                 | Review                                                                                          | [Design-system implementation notes](../architecture/adr/ADR-011-design-system.md) |
| G-12 | **No remote content in the main WebView.** No remote fonts, images or scripts.                                                                                                                  | Test: production CSP                                                                            |                                                                                    |
| G-13 | **Evidence from the target.** Design evidence for acceptance comes from WebKitGTK on Ubuntu 26.04 LTS. Other browsers are supplementary.                                                        | Review                                                                                          | [ADR-014](../architecture/adr/ADR-014-platform-support.md)                         |

## UI review checklist

Copy this into pull requests that change the UI.

- [ ] Screenshots in Light and Dark at the default window size, taken in WebKitGTK on Ubuntu 26.04 LTS (G-10, G-13)
- [ ] Nothing on screen claims more than the backend reported; missing data shows "unknown" (G-01)
- [ ] No text from a process or program appears as trusted UI (G-02)
- [ ] New colours are tokens (G-03)
- [ ] No new shortcut takes a key the terminal needs (G-04)
- [ ] Destructive actions confirm and name the consequence (G-09)
- [ ] New dependencies recorded in the design-system implementation notes (G-11)

## Exceptions

A pull request that cannot meet a guardrail states which one, why, and when the exception ends. The owner approves it, and a tracking issue is opened. Exceptions to G-01, G-02 and G-12 are not granted; those protect the security invariants.

## How the checks are built

The tests and scans are Node tests that read source files, like `tests/security.test.mjs`, with no new dependencies.
