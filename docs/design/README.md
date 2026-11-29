# Design documentation

- **Status:** Proposed for review
- **Date:** 2026-11-29
- **Applies to:** the lets-see desktop workbench (Tauri, React and WebKitGTK) on Ubuntu 26.04 LTS [#168]
- **Direction:** ADR-016, terminal first [#233]

These documents describe how lets-see should look, behave and be checked. They cover eleven related terms that are often used interchangeably. This page:

- defines each term and the question it answers;
- shows how the terms depend on each other;
- records what exists today and what is missing;
- lists follow-up work.

## Documents

| Document                                                            | Answers                                                                               | Status                        |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ----------------------------- |
| [Design philosophy](design-philosophy.md)                           | Why is a design right, and which principle wins in a conflict?                        | Proposed                      |
| [Creative direction](creative-direction.md)                         | What experience are we aiming for, and what should it never feel like?                | Proposed                      |
| [Brand aesthetics](brand-aesthetics.md)                             | Which qualities should the product express?                                           | Proposed                      |
| [Visual identity](visual-identity.md)                               | How is lets-see recognised: name, mark, icon, colour, type?                           | Proposed                      |
| [Design language](design-language.md)                               | What do shapes, colours, type, icons, motion and words mean in the UI?                | Proposed                      |
| [Design system](design-system.md)                                   | Which tokens, components and patterns implement the language, and how do they change? | Proposed; builds on [PR #314] |
| [Information architecture](information-architecture.md)             | What exists, what is it called and where does it live?                                | Proposed                      |
| [Navigation and workflow architecture](navigation-and-workflows.md) | How do people move around and complete tasks?                                         | Proposed                      |
| [Behavioural defaults](behavioural-defaults.md)                     | What does the app do before anyone changes a setting?                                 | Proposed                      |
| [Design guardrails](design-guardrails.md)                           | What must never ship, and what stops it?                                              | Proposed                      |
| [Visual regression testing](visual-regression-testing.md)           | How is unintended visual change caught before merge?                                  | Proposed                      |

## How the terms fit together

```text
Design philosophy ............ why: ranked beliefs that settle trade-offs
└── Creative direction ........ where: north star, mood, signature moments
    ├── Brand aesthetics ...... how it should feel: named qualities
    └── Visual identity ....... how it is recognised: name, mark, icon, colour, type
        └── Design language ... what the parts mean: colour roles, status words, motion, voice
            └── Design system . how it is built: tokens, components, patterns, governance

Information architecture ..... what exists, what it is called, where it lives
└── Navigation and workflows . how people move and get work done

Behavioural defaults ......... what happens before anyone changes a setting
Design guardrails ............ what must never happen, and the check that stops it
Visual regression testing .... how unintended visual change is caught
```

- **How often each layer changes:** the upper layers rarely, and only with owner sign-off; the lower layers with the code, checked by tests.
- **When documents disagree,** the higher layer wins until the lower one is updated.
- **Guardrails apply everywhere.** They turn the most important principles and security invariants into checks.

## The terms compared

| Term                                 | Typical contents                                                                                  | Often confused with  | How to tell them apart                                                                                             |
| ------------------------------------ | ------------------------------------------------------------------------------------------------- | -------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Design philosophy                    | Principles, priorities, worked trade-offs                                                         | Creative direction   | Philosophy is _why_ and holds for years; direction is the _target experience_ and can be revisited each milestone. |
| Creative direction                   | North star, mood, references and anti-references, signature moments                               | Brand aesthetics     | Direction is the destination; aesthetics are the qualities you use to get there.                                   |
| Brand aesthetics                     | Qualities, "is / is not", evaluation tests                                                        | Visual identity      | Aesthetics are qualities; identity is concrete assets.                                                             |
| Visual identity                      | Name, logomark, wordmark, icon, brand colour, typography, usage rules                             | The whole UI         | Identity is the recognisable subset that also appears outside the app.                                             |
| Design language                      | Layout grammar, colour roles, status and authority vocabulary, motion, icons, voice, data formats | Design system        | The language defines meaning; the system is code that expresses it.                                                |
| Design system                        | Tokens, components, patterns, contribution rules                                                  | A UI library         | A system is ours, with governance; a library is a dependency we might use inside it.                               |
| Information architecture             | Object model, glossary, placement rules, settings structure                                       | Navigation           | IA is the map; navigation is moving across it.                                                                     |
| Navigation and workflow architecture | Focus model, shortcuts, pointer conventions, end-to-end workflows                                 | IA                   | Navigation covers mechanics and journeys, not what objects exist.                                                  |
| Behavioural defaults                 | Default values with reasons and sources                                                           | Settings UI          | Defaults are values and their rationale; the settings UI is how people change them.                                |
| Design guardrails                    | Numbered rules with enforcement                                                                   | Guidelines           | A guardrail has a check; a guideline relies on judgement.                                                          |
| Visual regression testing            | Baselines, environment controls, thresholds, update workflow                                      | Screenshot artifacts | An artifact is for a person to look at; VRT compares automatically and fails the build.                            |

## Analysis: current state and gaps

### Design philosophy

**Exists:** principles scattered through the backlog:

- terminal first (ADR-016 [#233]);
- UI claims must reflect real enforcement (SI-15 [#154]);
- accessibility (NFR-13 [#182]);
- core work without inspectors (NFR-21 [#190]);
- no activity bar and only truthful status (DEV-004 [#226]).

**Gap:** one ranked statement that settles trade-offs, with examples.

### Creative direction

**Exists:** nothing written. [PR #314] replaces the agent-era tagline with ADR-016's description as an interim line.

**Gap:** a north star, mood, anti-references and signature moments.

### Brand aesthetics

**Exists:** implied by [PR #314]: neutral surfaces, one accent, hairlines, system fonts.

**Gap:** named qualities and simple review tests. The welcome screen's large rounded cards should not carry into tool surfaces.

### Visual identity

**Exists:** the `>_` mark, a lowercase name and a blue accent. The only icon asset is a 32×32 PNG.

**Gaps:**

- an SVG master and a symbolic icon for GNOME;
- a current tagline and usage rules;
- **an application ID.** `dev.lets-see.desktop` should be decided before settings persistence (DEV-005 [#227]) or packaging (DEV-007 [#229]), because Tauri derives the data directories from it.

### Design language

**Exists:** control conventions in the ADR-011 implementation notes ([PR #314]).

**Gaps:**

- colour roles beyond accent, focus and error;
- the status, authority and provenance vocabularies;
- iconography, motion rules, voice and tone, and data formats.

### Design system

**Exists:** PR #314 adds 26 tokens, Light, Dark and System themes, nine control types, a development showcase and component tests.

**Gaps:**

- tokens for status, authority, diffs and selection, and a separate terminal palette;
- terminal-specific components;
- a component contract and contribution rules.

### Information architecture

**Exists:** the objects are defined across requirements (sessions, commands, change sets, graphs, policy decisions, AI accounts).

**Gaps:** one object model, a glossary, a placement rule for new UI, and a settings structure.

### Navigation and workflow architecture

**Exists:** DEV-002 and DEV-003 key handling, #231 selection keys, and the layout plans in DEV-004.

**Gaps:**

- a focus model, a shortcut conflict policy and the end-to-end workflows;
- **two conflicts already in the code:** F10 opens the app menu but quits htop and Midnight Commander; Ctrl+Q quits the app but is flow control in terminals.

### Behavioural defaults

**Exists:** many defaults are decided in security and privacy issues (OSC 52 deny, fail closed, no telemetry, opt-in shell hooks), but they are not collected.

**Gaps:**

- one table with values, reasons and sources;
- open values to decide: terminal output persistence, history retention, scrollback length, consent design.

### Design guardrails

**Exists:** the rules exist as security invariants and NFRs. Only the CSP test and the reduced-motion handling enforce anything in UI code.

**Gap:** numbered guardrails with automated checks and a review checklist.

### Visual regression testing

**Exists:** the smoke test saves screenshots for people to look at.

**Gaps:**

- baselines and automated comparison;
- environment controls and thresholds;
- an update workflow that keeps CI permissions read-only.

## How to use and change these documents

- **Status:** each document starts as _Proposed_. The owner marks it _Accepted_; after that it changes through pull requests.
- **UI pull requests** link the documents they rely on and complete the [UI review checklist](design-guardrails.md#ui-review-checklist).
- **Owner sign-off** is needed to change the philosophy, creative direction, aesthetics, identity or guardrails.
- **With the code:** the design system, defaults and visual baselines change in the same pull request as the code that uses them.
- **Related decisions:** these documents do not replace ADRs. Component and dependency decisions stay in ADR-011 [#165]; analysis tooling in ADR-031 [#375].

## Proposed follow-up issues

These are not yet created; open them once the documents are accepted.

1. Choose the application ID before DEV-005 and DEV-007 ([visual identity](visual-identity.md#application-id-decide-soon)).
2. Resolve the F10 and Ctrl+Q conflicts before terminal panes land in M1 ([navigation](navigation-and-workflows.md#current-state)).
3. Visual regression phase 1: baselines and comparison in the smoke test ([visual regression testing](visual-regression-testing.md#coverage-plan)).
4. Guardrail checks G-02, G-05 and G-04 as Node tests ([guardrails](design-guardrails.md#building-the-checks)).
5. An SVG app icon, a symbolic icon and an outlined wordmark ([visual identity](visual-identity.md#app-icon-deliverables)).
6. Choose the tagline that replaces PR #314's interim line ([visual identity](visual-identity.md#tagline)).
7. Add tokens for status, authority, selection and the terminal palette as M1 and M2 need them ([design system](design-system.md#proposed-token-additions)).
8. Choose an icon set, recording the decision in the ADR-011 notes ([design language](design-language.md#iconography)).

[#154]: https://github.com/xavieryeo/lets-see/issues/154
[#165]: https://github.com/xavieryeo/lets-see/issues/165
[#168]: https://github.com/xavieryeo/lets-see/issues/168
[#182]: https://github.com/xavieryeo/lets-see/issues/182
[#190]: https://github.com/xavieryeo/lets-see/issues/190
[#226]: https://github.com/xavieryeo/lets-see/issues/226
[#227]: https://github.com/xavieryeo/lets-see/issues/227
[#229]: https://github.com/xavieryeo/lets-see/issues/229
[#233]: https://github.com/xavieryeo/lets-see/issues/233
[#375]: https://github.com/xavieryeo/lets-see/issues/375
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
