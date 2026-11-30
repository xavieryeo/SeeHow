"""Exercise the release app and the development controls on a private Wayland display."""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import dbus
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.webkitgtk.service import Service


APP = Path("src-tauri/target/release/seehow").resolve()
MONITOR = [1280, 900]


def input_session():
    bus = dbus.SessionBus()
    name = "org.gnome.Mutter.RemoteDesktop"
    manager = dbus.Interface(bus.get_object(name, "/org/gnome/Mutter/RemoteDesktop"), name)
    session = dbus.Interface(bus.get_object(name, manager.CreateSession()), name + ".Session")
    session.Start()
    # Mutter creates virtual devices on their first event. Have both devices
    # present when GTK maps the window so the first shortcut reaches WebKit.
    session.NotifyKeyboardKeycode(42, True)  # Left Shift
    session.NotifyKeyboardKeycode(42, False)
    session.NotifyPointerMotionRelative(0, 0)
    return session


def press_keys(seat, *keycodes):
    # Linux input keycodes sent to Mutter's virtual seat.
    for code in keycodes:
        seat.NotifyKeyboardKeycode(code, True)
    for code in reversed(keycodes):
        seat.NotifyKeyboardKeycode(code, False)


# WCAG 2.2 contrast measured from WebKitGTK's computed colours, so the result
# describes what the release WebView paints. Backgrounds are blended up the
# ancestor chain, so a transparent control is measured against what is behind it.
CONTRAST_JS = r"""
const parse = (value) => {
  const match = /^rgba?\((.+)\)$/.exec(value);
  if (!match) throw new Error(`Unexpected colour format: ${value}`);
  const [r, g, b, a = 1] = match[1].split(/[\s,/]+/).filter(Boolean).map(Number);
  return [r, g, b, a];
};
const blend = ([r, g, b, a], [R, G, B]) =>
  [r * a + R * (1 - a), g * a + G * (1 - a), b * a + B * (1 - a)];
const behind = (element) => {
  const layers = [];
  for (let node = element; node; node = node.parentElement) {
    const colour = parse(getComputedStyle(node).backgroundColor);
    if (colour[3] > 0) layers.push(colour);
    if (colour[3] === 1) break;
  }
  return layers.reduceRight((base, layer) => blend(layer, base), [255, 255, 255]);
};
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((c) => {
    c /= 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (a, b) => {
  const [high, low] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (high + 0.05) / (low + 0.05);
};
const measure = (element, property, against) => {
  const background = behind(against);
  const colour = blend(parse(getComputedStyle(element)[property]), background);
  return ratio(colour, background);
};
"""

TEXT, NON_TEXT = 4.5, 3.0
# Every visible match is measured. A border is measured against the background
# outside it, which is the parent's.
CONTRAST_PAIRS = [
    ("h1", "color", TEXT),
    (".intro", "color", TEXT),
    (".theme-picker", "color", TEXT),
    (".theme-picker select", "color", TEXT),
    (".check h2", "color", TEXT),
    (".check p", "color", TEXT),
    (".check button", "color", TEXT),
    ("footer", "color", TEXT),
    (".window-title", "color", TEXT),
    (".app-menu summary", "color", TEXT),
    (".window-buttons button", "color", TEXT),
    (".theme-picker select", "borderTopColor", NON_TEXT),
]


def check_contrast(driver, theme):
    results = driver.execute_script(CONTRAST_JS + """
      return arguments[0].map(([selector, property]) =>
        [...document.querySelectorAll(selector)]
          .filter((element) => element.getClientRects().length > 0)
          .map((element) => measure(element, property,
            property === "color" ? element : element.parentElement)));
    """, [[selector, prop] for selector, prop, _ in CONTRAST_PAIRS])
    lowest = {}
    for (selector, prop, minimum), ratios in zip(CONTRAST_PAIRS, results):
        assert ratios, f"{selector} is not visible in {theme}"
        value = min(ratios)
        assert value >= minimum, f"{selector} {prop} is {value:.2f}:1 in {theme}, below {minimum}:1"
        kind = "text" if minimum == TEXT else "non-text"
        if kind not in lowest or value < lowest[kind][0]:
            lowest[kind] = (value, f"{selector} {prop}")
    print(f"Contrast in {theme}: " + "; ".join(
        f"lowest {kind} {value:.2f}:1 ({where})" for kind, (value, where) in lowest.items()))


def check_focus_ring(driver):
    # Keyboard focus must draw an outline that stands out from what is next to
    # it. An inset outline sits on the control's own background.
    style, width, contrast = driver.execute_script(CONTRAST_JS + """
      const element = document.activeElement;
      const style = getComputedStyle(element);
      const inset = parseFloat(style.outlineOffset) < 0;
      return [style.outlineStyle, parseFloat(style.outlineWidth),
              measure(element, "outlineColor", inset ? element : element.parentElement)];
    """)
    assert style != "none" and width >= 2, (style, width)
    assert contrast >= NON_TEXT, f"Focus outline is {contrast:.2f}:1"
    print(f"Focus outline: {width:g}px {style}, {contrast:.2f}:1")


def check_themes(driver, wait):
    selector = Select(driver.find_element(By.CSS_SELECTOR, ".theme-picker select"))
    assert selector.first_selected_option.get_attribute("value") == "system"
    assert not driver.find_elements(By.ID, "showcase-title"), "Development showcase in release"

    colors = {}
    for theme in ("light", "dark"):
        selector.select_by_value(theme)
        wait.until(lambda d: d.execute_script(
            "return document.documentElement.dataset.theme === arguments[0]", theme
        ))
        # Buttons fade their background between themes. Measure and capture
        # the settled colours, not a frame partway through the transition.
        wait.until(lambda d: d.execute_script(
            "return document.getAnimations().every((a) => a.playState !== 'running')"
        ), f"{theme} theme transitions did not finish")
        colors[theme] = driver.execute_script("""
          return [document.documentElement, document.querySelector(".window-bar"),
                  document.querySelector(".check")].map(el => getComputedStyle(el).backgroundColor);
        """)
        check_contrast(driver, theme)
        # WebKit can report the new styles before Mutter presents the new frame.
        # Wait for identical captures on consecutive WebDriver polls.
        previous_frame = None

        def settled_frame(d):
            nonlocal previous_frame
            frame = d.get_screenshot_as_png()
            if frame == previous_frame:
                return frame
            previous_frame = frame
            return False

        Path(f"desktop-smoke-{theme}.png").write_bytes(wait.until(settled_frame))
    assert all(light != dark for light, dark in zip(colors["light"], colors["dark"])), colors

    selector.select_by_value("system")
    wait.until(lambda d: d.execute_script("""
      return document.documentElement.dataset.theme ===
        (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    """))


def check_window(driver, seat, process):
    wait = WebDriverWait(driver, 10)

    def control(label):
        return wait.until(conditions.element_to_be_clickable(
            (By.CSS_SELECTOR, f'[aria-label="{label}"]')
        ))

    def viewport():
        return driver.execute_script("return [innerWidth, innerHeight]")

    wait.until(lambda d: d.execute_script("return document.hasFocus()"), "Wayland keyboard focus")
    control("Maximize")
    title = driver.find_element(By.CSS_SELECTOR, ".window-title")
    ActionChains(driver).double_click(title).perform()
    control("Restore").click()
    control("Maximize").click()
    control("Restore")
    wait.until(lambda _: viewport() == MONITOR, "Mutter did not maximize the window")

    # The maximized, undecorated client fills the virtual output. Move the
    # compositor pointer to a known corner before targeting the title in CSS pixels.
    x, y = driver.execute_script("""
      const r = arguments[0].getBoundingClientRect();
      return [Math.floor(r.x + r.width / 2), Math.floor(r.y + r.height / 2)];
    """, title)
    seat.NotifyPointerMotionRelative(-2000, -2000)
    seat.NotifyPointerMotionRelative(x, y)
    wait.until(lambda d: d.execute_script("return arguments[0].matches(':hover')", title))
    seat.NotifyPointerButton(272, True)  # BTN_LEFT
    try:
        seat.NotifyPointerMotionRelative(6, 0)
        time.sleep(0.2)  # Let GTK hand the active pointer grab to Mutter.
        seat.NotifyPointerMotionRelative(0, 120)
        control("Maximize")
        wait.until(lambda _: viewport()[0] < MONITOR[0], "Title drag did not restore the window")
    finally:
        seat.NotifyPointerButton(272, False)

    # Compositor shortcuts change real window state outside the WebView.
    press_keys(seat, 56, 68)  # Alt+F10
    control("Restore")
    control("Restore").click()
    control("Maximize")
    width = viewport()[0]
    press_keys(seat, 56, 66)  # Alt+F8 starts keyboard resize
    press_keys(seat, 106)  # Right chooses the edge
    press_keys(seat, 106)
    press_keys(seat, 28)
    wait.until(lambda _: viewport()[0] != width, "Compositor resize did not reach WebKit")

    press_keys(seat, 68)
    wait.until(lambda d: d.switch_to.active_element.text == "About SeeHow")
    press_keys(seat, 15)  # Tab goes straight from About to Quit.
    wait.until(lambda d: d.switch_to.active_element.get_attribute("aria-keyshortcuts") == "Control+Q")
    check_focus_ring(driver)
    press_keys(seat, 42, 15)  # Shift+Tab
    wait.until(lambda d: d.switch_to.active_element.text == "About SeeHow")
    press_keys(seat, 28)
    wait.until(conditions.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open]")))
    # The favicon and both product images must resolve inside the packaged app.
    wait.until(lambda d: d.execute_script("""
      const images = [...document.querySelectorAll("img.brand")];
      const icon = document.querySelector('link[rel="icon"]').href;
      return images.length === 2 && images.every(img =>
        img.complete && img.naturalWidth > 0 && img.currentSrc === icon
        && new URL(img.currentSrc).protocol === location.protocol);
    """), "Packaged SeeHow artwork")
    press_keys(seat, 1)  # Escape
    wait.until(lambda d: d.switch_to.active_element.tag_name == "summary")
    decoration, thickness, outline, contrast = driver.execute_script(CONTRAST_JS + """
      const menu = document.activeElement;
      const style = getComputedStyle(menu);
      return [style.textDecorationLine, parseFloat(style.textDecorationThickness),
              style.outlineStyle, measure(menu, "textDecorationColor", menu)];
    """)
    assert decoration == "underline" and thickness >= 2 and outline == "none", (
        decoration, thickness, outline)
    assert contrast >= NON_TEXT, f"Menu focus underline is {contrast:.2f}:1"

    rejection = driver.execute_async_script("""
      const done = arguments[arguments.length - 1];
      window.__TAURI_INTERNALS__.invoke("plugin:window|set_decorations", {label: "main", value: true})
        .then(() => done("allowed"), e => done(String(e)));
    """)
    assert "not allowed" in rejection.lower() or "denied" in rejection.lower(), rejection

    check_themes(driver, wait)

    button = driver.find_element(By.CSS_SELECTOR, ".check button")
    status = (By.CSS_SELECTOR, ".check [role=status]")
    button.click()
    wait.until(conditions.text_to_be_present_in_element(status, "UI interaction confirmed."))
    Path("desktop-smoke.png").write_bytes(driver.get_screenshot_as_png())
    button.click()
    wait.until(conditions.text_to_be_present_in_element(status, "Ready to test."))

    control("Minimize").click()
    wait.until(lambda d: not d.execute_script("return document.hasFocus()"), "Window kept focus after minimize")
    press_keys(seat, 56, 15)  # Alt+Tab selects the single minimized window
    wait.until(lambda d: d.execute_script("return document.hasFocus()"), "Window did not regain focus")
    driver.execute_script("arguments[0].focus()", control("Close window"))
    press_keys(seat, 57)  # Space activates the focused close button
    wait.until(lambda _: not process.exists(), "Close left the application running")


def test_bundled_app():
    assert not Path("frontend/dist/tests/showcase.html").exists(), "Showcase page included in release"
    # Check the same diagnostic for a missing socket and a forced X11 backend.
    for override in ({"WAYLAND_DISPLAY": "missing-socket"}, {"GDK_BACKEND": "x11"}):
        refused = subprocess.run([APP], env={**os.environ, **override},
                                 capture_output=True, text=True, timeout=10)
        assert refused.returncode == 1 and "requires a native Wayland display" in refused.stderr, refused

    seat = input_session()
    options = ArgOptions()
    options.set_capability("webkitgtk:browserOptions", {"binary": str(APP)})
    service = Service(executable_path="/usr/bin/WebKitWebDriver")
    service.start()
    try:
        with webdriver.Remote(command_executor=service.service_url, options=options) as driver:
            pid = subprocess.check_output(["pgrep", "-P", str(service.process.pid), "-x", APP.name],
                                          text=True).strip()
            process = Path("/proc", pid)
            assert (process / "exe").resolve() == APP
            check_window(driver, seat, process)
    finally:
        service.stop()
        seat.Stop()


def check_showcase(driver, seat):
    wait = WebDriverWait(driver, 10)
    driver.get("http://127.0.0.1:1420")
    wait.until(lambda d: d.execute_script("""
      const img = document.querySelector('img.brand');
      return img?.complete && img.naturalWidth > 0 &&
        img.currentSrc === document.querySelector('link[rel="icon"]')?.href;
    """), "Development logo and favicon")
    assert not driver.find_elements(By.ID, "showcase-title"), "Showcase appeared on the welcome screen"

    driver.get("http://127.0.0.1:1420/tests/showcase.html")
    wait.until(conditions.visibility_of_element_located((By.ID, "showcase-title")))
    selector = Select(driver.find_element(By.CSS_SELECTOR, ".theme-picker select"))
    first, second = driver.find_elements(By.CSS_SELECTOR, '[role="tab"]')
    form = driver.find_element(By.CSS_SELECTOR, ".showcase form")
    field = form.find_element(By.TAG_NAME, "input")
    switch = driver.find_element(By.CSS_SELECTOR, '[role="switch"]')
    for theme in ("light", "dark"):
        selector.select_by_value(theme)
        first.click()
        form.find_element(By.CSS_SELECTOR, '[type="submit"]').click()
        assert field.get_attribute("aria-invalid") == "true"
        error = driver.find_element(By.ID, field.get_attribute("aria-describedby"))
        assert error.is_displayed() and error.text == "Enter a workspace name."
        switch.send_keys(Keys.SPACE)
        assert switch.is_selected()
        switch.send_keys(Keys.SPACE)
        assert not switch.is_selected()
        # Check the active indicator, control density and action hierarchy in the rendered UI.
        assert driver.execute_script("""
          const [tab, field, form] = arguments;
          const active = getComputedStyle(tab);
          const [submit, clear] = form.querySelectorAll('button');
          return active.borderBottomWidth === '2px'
            && active.borderBottomColor === active.color
            && active.backgroundColor === 'rgba(0, 0, 0, 0)'
            && getComputedStyle(document.body).fontSize === '14px'
            && [field, submit, clear].every(el => el.offsetHeight === 32)
            && getComputedStyle(submit).backgroundColor !== getComputedStyle(clear).backgroundColor;
        """, first, field, form)
        for element in (first, field, error):
            assert driver.execute_script(CONTRAST_JS + """
              return measure(arguments[0], 'color', arguments[0]);
            """, element) >= TEXT
        first.send_keys(Keys.ARROW_RIGHT)
        wait.until(lambda d: d.switch_to.active_element == second)
        assert second.get_attribute("aria-selected") == "true"
        help_button = driver.find_element(By.XPATH, "//button[.='Help']")
        opener = driver.find_element(By.XPATH, "//button[.='Open dialog']")
        driver.execute_script("arguments[0].focus()", opener)
        press_keys(seat, 15)  # Tab from Open dialog to Help.
        wait.until(lambda d: d.switch_to.active_element == help_button, "Tab did not focus Help")
        tip = wait.until(conditions.visibility_of_element_located((By.CSS_SELECTOR, '[role="tooltip"]')))
        assert help_button.get_attribute("aria-describedby") == tip.get_attribute("id")
        assert driver.execute_script(CONTRAST_JS + """
          return measure(arguments[0], 'color', arguments[0]);
        """, tip) >= TEXT
        wait.until(lambda d: d.execute_script("""
          const tip = arguments[0].getBoundingClientRect();
          const button = arguments[1].getBoundingClientRect();
          return tip.left >= 0 && tip.right <= innerWidth && tip.top >= 0
            && tip.bottom <= innerHeight && (tip.bottom <= button.top || tip.top >= button.bottom);
        """, tip, help_button))
        press_keys(seat, 1)  # Escape dismisses the focused tooltip.
        wait.until(conditions.invisibility_of_element_located((By.CSS_SELECTOR, '[role="tooltip"]')))
        assert driver.switch_to.active_element == help_button
        assert driver.execute_script("""
          return matchMedia('(prefers-reduced-motion: reduce)').matches &&
            getComputedStyle(arguments[0]).transitionDuration === '0s';
        """, help_button), "Reduced motion must remove the button transition"


def test_development_controls():
    # Use WebKitGTK's MiniBrowser for the Vite-only showcase; the release binary omits it.
    with subprocess.Popen(["node", "node_modules/vite/bin/vite.js", "frontend"]) as server:
        try:
            def vite_ready(_):
                if server.poll() is not None:
                    raise RuntimeError("Vite exited before serving the showcase")
                try:
                    with urlopen("http://127.0.0.1:1420", timeout=1) as page:
                        return page.status == 200
                except URLError:
                    return False

            WebDriverWait(server, 15).until(vite_ready)
            subprocess.run(["gsettings", "set", "org.gnome.desktop.interface",
                            "enable-animations", "false"], check=True)
            seat = input_session()
            try:
                with webdriver.WebKitGTK(service=Service("/usr/bin/WebKitWebDriver")) as driver:
                    check_showcase(driver, seat)
            finally:
                seat.Stop()
        finally:
            server.terminate()


if __name__ == "__main__":
    if sys.argv[1:] == ["--check-window"]:
        test_bundled_app()
        test_development_controls()
    else:
        # Mutter launches the check once its virtual monitor is ready and forwards failure.
        with tempfile.TemporaryDirectory() as runtime:
            env = os.environ.copy()
            for name in ("DISPLAY", "WAYLAND_DISPLAY", "WAYLAND_SOCKET", "GDK_BACKEND"):
                env.pop(name, None)
            env.update(XDG_RUNTIME_DIR=runtime, XDG_CONFIG_HOME=runtime, GSETTINGS_BACKEND="keyfile",
                       LIBGL_ALWAYS_SOFTWARE="1", TAURI_WEBVIEW_AUTOMATION="true")
            subprocess.run(["dbus-run-session", "--", "mutter", "--headless", "--no-x11",
                            "--virtual-monitor", "x".join(map(str, MONITOR)),
                            "--", sys.executable, __file__, "--check-window"], env=env, check=True)
