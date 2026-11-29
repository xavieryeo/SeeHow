# Design documentation

These documents describe how SeeHow looks, behaves and is checked at the end of milestone M1. SeeHow is a terminal-first desktop workbench built with Tauri, React and WebKitGTK on Ubuntu 26.04 LTS.

The documents hold the intent of the current milestone. When M1 ends, everything they say is true of the app. When the next milestone starts, they are rewritten to its intent.

## M1

SeeHow opens into one terminal tab that runs the user's login shell in the home folder as a native session. The tab and the status bar show the session's state and its "Native" authority. The terminal renders full-screen programs faithfully, and app shortcuts leave the keys those programs use alone.

## Documents

| Document                                                            | Answers                                                                               |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| [Design philosophy](design-philosophy.md)                           | Why is a design right, and which principle wins in a conflict?                        |
| [Creative direction](creative-direction.md)                         | What experience are we aiming for, and what should it never feel like?                |
| [Visual identity](visual-identity.md)                               | How is SeeHow recognised: name, mark, colour, type?                                   |
| [Product logo](product-logo.md)                                     | How is the logo drawn, used and exported?                                             |
| [Design language](design-language.md)                               | What do shapes, colours, type, icons, motion and words mean in the UI?                |
| [Design system](design-system.md)                                   | Which tokens, components and patterns implement the language, and how do they change? |
| [Information architecture](information-architecture.md)             | What exists, what is it called and where does it live?                                |
| [Navigation and workflow architecture](navigation-and-workflows.md) | How do people move around and complete tasks?                                         |
| [Behavioural defaults](behavioural-defaults.md)                     | What does the app do before anyone changes a setting?                                 |
| [Design guardrails](design-guardrails.md)                           | What must never ship, and what stops it?                                              |
| [Visual regression testing](visual-regression-testing.md)           | How is unintended visual change caught before merge?                                  |

## How the terms fit together

```text
Design philosophy ............ why: ranked beliefs that settle trade-offs
└── Creative direction ........ where: north star, mood, signature moments
    └── Visual identity ....... how it is recognised: name, mark, colour, type
        └── Design language ... what the parts mean: colour roles, status words, motion, voice
            └── Design system . how it is built: tokens, components, patterns, governance

Information architecture ..... what exists, what it is called, where it lives
└── Navigation and workflows . how people move and get work done

Behavioural defaults ......... what happens before anyone changes a setting
Design guardrails ............ what must never happen, and the check that stops it
Visual regression testing .... how unintended visual change is caught
```

- **How often each layer changes:** the upper layers rarely; the lower layers with the code, checked by tests.
- **When documents disagree,** the higher layer wins until the lower one is updated.
- **Guardrails apply everywhere.** They turn the most important principles and security invariants into checks.

## The terms compared

| Term                                 | Typical contents                                                                    | Often confused with  | How to tell them apart                                                                                             |
| ------------------------------------ | ----------------------------------------------------------------------------------- | -------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Design philosophy                    | Principles, priorities, worked trade-offs                                           | Creative direction   | Philosophy is _why_ and holds for years; direction is the _target experience_ and can be revisited each milestone. |
| Creative direction                   | North star, mood, references and anti-references, signature moments                 | Visual identity      | Direction is the experience to aim for; identity is the concrete assets that carry it.                             |
| Visual identity                      | Name, logomark, wordmark, brand colour, typography, usage rules                     | The whole UI         | Identity is the recognisable subset that also appears outside the app.                                             |
| Design language                      | Layout grammar, colour roles, status and authority vocabulary, motion, icons, voice | Design system        | The language defines meaning; the system is code that expresses it.                                                |
| Design system                        | Tokens, components, patterns, contribution rules                                    | A UI library         | A system is ours, with governance; a library is a dependency we might use inside it.                               |
| Information architecture             | Object model, glossary, placement rules                                             | Navigation           | IA is the map; navigation is moving across it.                                                                     |
| Navigation and workflow architecture | Focus model, shortcuts, pointer conventions, end-to-end workflows                   | IA                   | Navigation covers mechanics and journeys, not what objects exist.                                                  |
| Behavioural defaults                 | Default values with reasons                                                         | Settings UI          | Defaults are values and their rationale; the settings UI is how people change them.                                |
| Design guardrails                    | Numbered rules with enforcement                                                     | Guidelines           | A guardrail has a check; a guideline relies on judgement.                                                          |
| Visual regression testing            | Baselines, environment controls, thresholds, update workflow                        | Screenshot artifacts | An artifact is for a person to look at; VRT compares automatically and fails the build.                            |

## Definitions

### Design philosophy

A design philosophy is the small set of beliefs every design decision is tested against, ranked so that it can settle disagreements. Features and styles can change, principles should not.

It answers **why** a design is right, not **how** it looks. It is not a style guide (that is the [design language](design-language.md)), a feature list (that is the backlog) or a mood (that is the [creative direction](creative-direction.md)).

### Creative direction

Creative direction sets the intended experience: a north star, the mood, references and anti-references, and the few signature moments that should make SeeHow recognisable. It turns the philosophy into a target people can picture and judge designs against.

It sits between the philosophy (why) and the concrete work: [visual identity](visual-identity.md) supplies the assets, and the [design language](design-language.md) and [design system](design-system.md) make it real. It is not a component specification or a logo.

### Visual identity

Visual identity is the set of concrete, recognisable elements and the rules for using them: the name, logomark, wordmark, app icon, brand colour, typography and imagery. Aesthetics describe qualities; identity is the assets that carry them. It is a small subset of the UI, but it is what people remember and what appears outside the app: launcher, dock, software centre, README.

### Design language

The design language is the vocabulary and grammar of the interface: layout, shape, colour roles, type roles, iconography, motion, states and words. It says what each part **means**. The [design system](design-system.md) implements it in tokens and components; the language is what those must express.

### Design system

The design system is the implementation of the design language: tokens, components, patterns, their documentation and the rules for changing them. SeeHow builds it from React, native HTML controls and CSS custom properties, without a component library.

The design language says what the parts mean. The design system is how those meanings become reusable, testable code.

### Information architecture

Information architecture (IA) defines what exists in the product, what each thing is called, how things are grouped and where they live on screen. It is the map that [navigation](navigation-and-workflows.md) runs on. Navigation is how you move across the map; IA is the map itself.

### Navigation and workflow architecture

Navigation architecture is how people move through the [information architecture](information-architecture.md): the focus model, keyboard and pointer conventions, and shortcuts. Workflow architecture is how they complete end-to-end tasks: the steps, states, feedback and failure handling. The IA defines what exists; navigation and workflows define how you get there and get work done.

### Behavioural defaults

Behavioural defaults are what the app does before anyone changes a setting. Most people never change most settings, so the defaults **are** the product for them. Defaults are also where security and privacy are won or lost: a safe option that is off by default protects nobody.

The [behavioural defaults](behavioural-defaults.md) list each default with its reason.

### Design guardrails

Design guardrails are the rules a design must never break, each paired with the check that enforces it. They come from the [design philosophy](design-philosophy.md), the security invariants and the accessibility requirements. Principles guide judgement; guardrails do not depend on judgement. A guardrail is only useful if a test, a lint rule or a named review step can catch a violation before merge.

Guardrails are not preferences. "Use the accent for primary actions" is design language. "Never show a security state the backend has not reported" is a guardrail.

### Visual regression testing

Visual regression testing (VRT) catches **unintended** visual change before merge. It renders known screens in a fixed environment, compares them with approved images (baselines), and fails when the difference goes past a threshold. Intended changes update the baselines in the same pull request, so reviewers see the before-and-after images. VRT enforces [G-15](design-guardrails.md).

VRT checks appearance, not behaviour. Keyboard behaviour, accessibility semantics, contrast and performance have their own tests.

## Working with these documents

- **UI pull requests** link the documents they rely on and complete the [UI review checklist](design-guardrails.md#ui-review-checklist).
- **With the code:** the design system, defaults and visual baselines change in the same pull request as the code that uses them.
- **Related decisions:** these documents do not replace ADRs, which still record component and dependency decisions.
