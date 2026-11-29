# Visual regression testing

## What this is

Visual regression testing (VRT) catches **unintended** visual change before merge. It renders known screens in a fixed environment, compares them with approved images (baselines), and fails when the difference goes past a threshold. Intended changes update the baselines in the same pull request, so reviewers see the before-and-after images. VRT enforces [G-15](design-guardrails.md).

VRT checks appearance, not behaviour. Keyboard behaviour, accessibility semantics, contrast and performance have their own tests.

## Approach

Use the real app in the real engine. SeeHow renders in the system WebKitGTK inside Tauri, so screenshots from Chromium, or from a separately bundled WebKit build, would test a different engine ([G-18](design-guardrails.md)). VRT extends the desktop smoke harness (`tests/desktop-smoke.py`), which runs the release build under headless Mutter on Ubuntu 26.04 LTS and drives it through WebKitWebDriver.

| Layer     | What it checks                                                                       | How                                                                                                                        |
| --------- | ------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| Tokens    | Contrast and theme completeness                                                      | Contrast test over token pairs ([G-04](design-guardrails.md)); not pixels                                                  |
| App views | Title bar, tab strip, status bar, menu and dialogs, both themes, two window sizes    | Screenshots of the release build through the smoke harness                                                                 |
| Terminal  | Rendering of fixture streams: colours, attributes, Unicode widths, cursor, selection | Terminal state snapshots from the conformance harness as the primary check, plus pixel baselines for theming and rendering |

For the terminal, state comes first. Whether a stream produced the right cells, attributes and cursor position is a conformance question, best answered by comparing terminal state. Pixels catch what state cannot: fonts, palette, cursor drawing, selection colour and pane borders.

## Environment and determinism

Pixel comparisons are only meaningful in a stable environment.

| Source of variation  | Control                                                                                                                                                                                    |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Engine and graphics  | The pinned `ubuntu-26.04` CI runner, WebKitGTK from the Ubuntu archive, software rendering (Mesa llvmpipe); versions recorded with the baselines                                           |
| Fonts                | Install the reference desktop's default fonts in CI and record their package versions                                                                                                      |
| Display              | Headless Mutter virtual monitor at a fixed resolution, scale factor 1                                                                                                                      |
| Window size          | Fixed per case: default 900×620 and minimum 420×380                                                                                                                                        |
| Motion               | Reduced motion forced through GNOME's animation setting where WebKitGTK follows it; otherwise a `data-visual-test` root attribute, set through WebDriver, applies the reduced-motion rules |
| Caret and scrollbars | Hidden in visual test mode (`caret-color: transparent`; overlay scrollbars hidden)                                                                                                         |
| Time and data        | Fixtures only; clocks and timestamps frozen in fixtures                                                                                                                                    |
| Hover and focus      | Set explicitly through WebDriver actions; the pointer is moved away between cases                                                                                                          |

**Native popups.** WebKitGTK draws some controls outside the web page, such as the open list of a native `<select>`. WebView screenshots do not include them. Cover them by manual review or a compositor-level capture.

## Baselines

- **Location:** `tests/visual/baselines/`, as PNG files. `.gitattributes` already treats `*.png` as binary.
- **Naming:** `<view>--<state>--<theme>--<width>x<height>.png`, for example `window-bar--menu-open--dark--900x620.png`.
- **Environment record:** `tests/visual/baselines/environment.json` holds the WebKitGTK, Mesa and font package versions used to create them.
- **Size:** move to Git LFS only if the folder grows past about 20 MB.

## Comparison

- **Tool:** compare in the existing Python harness with Pillow (`python3-pil` from the Ubuntu archive). This adds no npm dependency.
- **Rule:** count pixels whose difference in any channel exceeds the tolerance; fail when the count exceeds the case's limit.
- **Thresholds:**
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

## Coverage

- **App views:** the window with the terminal tab and status bar; the menu open; the About dialog; the quit confirmation. Light and Dark at 900×620, and the window at 420×380.
- **Terminal fixtures:** 16, 256 and 24-bit colour charts; SGR attributes; CJK, emoji and combining characters; box drawing; cursor shapes; selection; an alternate-screen program; the scrollback truncation notice.

## What VRT does not cover

- **Behaviour and keyboard paths:** component and smoke tests.
- **Accessibility semantics:** component tests and manual screen reader checks.
- **Contrast:** the token contrast test.
- **Performance:** latency and throughput tests.
