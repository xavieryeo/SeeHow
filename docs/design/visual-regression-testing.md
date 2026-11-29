# Visual regression testing

- **Status:** Proposed
- **Date:** 2026-11-29
- **Changes need:** review
- **Enforces:** [G-17](design-guardrails.md) and the [design system](design-system.md) component contract

## What this is

Visual regression testing (VRT) catches **unintended** visual change before merge. It renders known screens in a fixed environment, compares them with approved images (baselines), and fails when the difference goes past a threshold. Intended changes update the baselines in the same pull request, so reviewers see the before-and-after images.

VRT checks appearance, not behaviour. Keyboard behaviour, accessibility semantics, contrast and performance have their own tests.

## Current state

- `tests/desktop-smoke.py` launches the release executable under headless Mutter with XWayland disabled, drives it through WebKitWebDriver, and saves one screenshot (`desktop-smoke.png`) as a CI artifact for people to inspect.
- [PR #314] extends the smoke test to capture both themes.
- **Missing:** baselines, automated comparison, determinism controls and an update workflow.
- DEV-003 [#225] asks for "visual regression evidence".

## Approach

Use the real app in the real engine. lets-see renders in the system WebKitGTK inside Tauri, so screenshots from Chromium, or from a separately bundled WebKit build, would test a different engine ([G-20](design-guardrails.md)). The existing smoke harness already runs the release build on Ubuntu 26.04 LTS, so VRT extends it rather than adding a new framework.

| Layer      | What it checks                                                                       | How                                                                                                                                         |
| ---------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Tokens     | Contrast and theme completeness                                                      | Contrast test over token pairs ([G-04](design-guardrails.md)); not pixels                                                                   |
| Components | Each shared component in each state, both themes                                     | Screenshots of the showcase, rendered in the app's WebView in a test build                                                                  |
| App views  | Title bar, menus, dialogs and main layouts, both themes, several window sizes        | Screenshots of the release build through the smoke harness                                                                                  |
| Terminal   | Rendering of fixture streams: colours, attributes, Unicode widths, cursor, selection | Terminal state snapshots from the conformance harness (DEV-018 [#361]) as the primary check, plus pixel baselines for theming and rendering |

For the terminal, state comes first. Whether a stream produced the right cells, attributes and cursor position is a conformance question, best answered by comparing terminal state. Pixels catch what state cannot: fonts, palette, cursor drawing, selection colour and pane borders.

## Environment and determinism

Pixel comparisons are only meaningful in a stable environment.

| Source of variation  | Control                                                                                                                                                                                                                         |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Engine and graphics  | The pinned `ubuntu-26.04` CI runner, WebKitGTK from the Ubuntu archive, software rendering (Mesa llvmpipe, already installed in CI); versions recorded with the baselines                                                       |
| Fonts                | Install the reference desktop's default fonts in CI and record their package versions                                                                                                                                           |
| Display              | Headless Mutter virtual monitor at a fixed resolution, scale factor 1                                                                                                                                                           |
| Window size          | Fixed per case: default 900×620, minimum 420×380, maximised                                                                                                                                                                     |
| Motion               | Reduced motion forced, or a `data-visual-test` root attribute set through WebDriver that applies the reduced-motion rules. Check whether WebKitGTK follows GNOME's animation setting; if it does, the attribute is unnecessary. |
| Caret and scrollbars | Hidden in visual test mode (`caret-color: transparent`; overlay scrollbars hidden)                                                                                                                                              |
| Time and data        | Fixtures only; clocks and timestamps frozen in fixtures                                                                                                                                                                         |
| Hover and focus      | Set explicitly through WebDriver actions; the pointer is moved away between cases                                                                                                                                               |

**Native popups.** WebKitGTK draws some controls outside the web page, such as the open list of a native `<select>`. WebView screenshots do not include them. Cover them by manual review or a compositor-level capture.

## Baselines

- **Location:** `tests/visual/baselines/`, as PNG files. `.gitattributes` already treats `*.png` as binary.
- **Naming:** `<view>--<state>--<theme>--<width>x<height>.png`, for example `window-bar--menu-open--dark--900x620.png`.
- **Environment record:** `tests/visual/baselines/environment.json` holds the WebKitGTK, Mesa and font package versions used to create them.
- **Size:** a few hundred kilobytes per milestone at first. Move to Git LFS only if the folder grows past about 20 MB.

## Comparison

- **Tool:** compare in the existing Python harness with Pillow (`python3-pil` from the Ubuntu archive). This adds no npm dependency. An alternative is `pixelmatch` in Node.
- **Rule:** count pixels whose difference in any channel exceeds the tolerance; fail when the count exceeds the case's limit.
- **Starting thresholds:**
  - channel tolerance of 1/255 and zero differing pixels;
  - the environment is pinned, so any difference is real until proven otherwise;
  - loosen a case only with evidence, recording the reason next to it.
- **Masking:** avoid it. Mask a region only when its content is dynamic by design, and document why.

## Workflow

**On every pull request** that changes UI files:

- the desktop job captures every case and compares it with the baselines;
- for each difference it uploads the expected, actual and highlighted-difference images as an artifact, and lists the cases in the job summary;
- the check fails when any case differs.

**To accept an intended change:**

1. Run the workflow with `update_baselines` set. It uploads the new baselines as an artifact and does not commit anything.
2. Download them, check them, and commit them in the same pull request. GitHub shows image diffs in the review.
3. The reviewer approves the visual change together with the code.

The workflow keeps `contents: read`; nothing is committed automatically.

**When the environment changes** (for example a runner image update with a new WebKitGTK): if the recorded versions differ, the job reports the difference before comparing. Refresh the baselines in a separate pull request, so unrelated work is not blocked by environment churn.

**Flaky cases:** quarantine them with an issue the same day; never retry until they pass. A quarantined case is fixed or removed within one milestone.

## Coverage plan

| Phase | When                                       | Cases                                                                                                                                                                                                          |
| ----- | ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Now (M0)                                   | Welcome screen; menu open; About dialog. Light and Dark at 900×620, and the welcome screen at 420×380. About 8 images.                                                                                         |
| 2     | After PR #314 merges                       | Showcase: each control in default, focus, disabled, error and loading states, both themes                                                                                                                      |
| 3     | M1, with DEV-009 [#295] and DEV-018 [#361] | Terminal fixtures: 16, 256 and 24-bit colour charts; SGR attributes; CJK, emoji and combining characters; box drawing; cursor shapes; selection; an alternate-screen program; the scrollback truncation notice |
| 4     | M3                                         | Tabs, panes, status bar, command palette, settings; scale factor 2; forced colours where WebKitGTK supports them                                                                                               |
| 5     | M6 onward                                  | File tree, editor, diff and merge view, commit graph, graph canvas                                                                                                                                             |

## What VRT does not cover

- **Behaviour and keyboard paths:** component and smoke tests.
- **Accessibility semantics:** component tests and manual screen reader checks.
- **Contrast:** the token contrast test.
- **Performance:** latency and throughput tests (NFR-02 [#171], NFR-05 [#174]).

## Open questions

- Pillow or `pixelmatch` for comparison?
- How should the showcase be exposed to the release smoke test without shipping it ([G-09](design-guardrails.md))? Options: a separate test build, or loading the development build in the same harness.
- How many window sizes per case before the suite becomes slow? Start with two and measure.

[#171]: https://github.com/xavieryeo/lets-see/issues/171
[#174]: https://github.com/xavieryeo/lets-see/issues/174
[#225]: https://github.com/xavieryeo/lets-see/issues/225
[#295]: https://github.com/xavieryeo/lets-see/issues/295
[#361]: https://github.com/xavieryeo/lets-see/issues/361
[PR #314]: https://github.com/xavieryeo/lets-see/pull/314
