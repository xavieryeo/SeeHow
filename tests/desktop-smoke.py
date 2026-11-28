"""Check the bundled WebKitGTK application under an X11 window manager."""
import shlex
import subprocess
import tempfile
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.webkitgtk.service import Service


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def window_ids():
    # The test starts one app on a dedicated Xvfb display. Window titles can
    # vary by WebKitGTK version and by the automation session.
    return [line.split()[0] for line in command("wmctrl", "-l").splitlines()]


def geometry(wid):
    for line in command("wmctrl", "-lG").splitlines():
        fields = line.split()
        if fields[0] == wid:
            return tuple(map(int, fields[2:6]))  # x, y, width, height
    raise AssertionError("Desktop window disappeared")


def check_window(driver):
    wait = WebDriverWait(driver, 15)
    def control(label):
        return wait.until(conditions.element_to_be_clickable(
            (By.CSS_SELECTOR, f'[aria-label="{label}"]')
        ))

    control("Maximize")
    clients = wait.until(lambda _: window_ids(), "Openbox did not list the application window")
    assert len(clients) == 1, command("wmctrl", "-lpG")
    wid = clients[0]

    def pointer_at(element):
        # WebDriver's element coordinates can lag GTK during a native resize.
        # Use the live layout and send real pointer events through X11.
        x, y = driver.execute_script("""
          const r = arguments[0].getBoundingClientRect();
          return [Math.floor(r.x + r.width / 2), Math.floor(r.y + r.height / 2)];
        """, element)
        command("xdotool", "mousemove", "--window", wid, str(x), str(y))

    def click(element):
        pointer_at(element)
        command("xdotool", "click", "1")

    # Openbox reports the native frame separately from the controls in the WebView.
    def top_frame_extent():
        values = command("xprop", "-id", wid, "_NET_FRAME_EXTENTS").partition(" = ")[2]
        return int(values.split(",")[2]) if values else 0

    wait.until(lambda _: top_frame_extent() == 0, "Custom title bar still has a system frame")
    for label in ("Use system title bar", "Use custom title bar"):
        command("xdotool", "key", "76")  # F10
        wait.until(lambda d: d.switch_to.active_element.text == "About lets-see")
        command("xdotool", "key", "Tab")
        wait.until(lambda d: d.switch_to.active_element.text == label)
        command("xdotool", "key", "Return")
        if label == "Use system title bar":
            wait.until(conditions.invisibility_of_element_located((By.CSS_SELECTOR, ".window-buttons")))
            wait.until(lambda _: top_frame_extent() > 0,
                       "Openbox did not add the system frame")
        else:
            control("Maximize")
            wait.until(lambda _: top_frame_extent() == 0,
                       "Openbox did not remove the system frame")

    # A double-click should maximize without starting a move.
    title = driver.find_element(By.CSS_SELECTOR, ".window-title")
    pointer_at(title)
    command("xdotool", "click", "--repeat", "2", "1")
    click(control("Restore"))
    control("Maximize")
    # Drag the actual title area with the system pointer, then resize from the WM.
    x, y, width, height = geometry(wid)
    pointer_at(title)
    command("xdotool", "mousedown", "1", "sleep", "0.3",
            "mousemove_relative", "--", "8", "3", "sleep", "0.3",
            "mousemove_relative", "--", "45", "30", "sleep", "0.1", "mouseup", "1")
    wait.until(lambda _: geometry(wid)[:2] != (x, y), "Title drag did not move the window")
    command("wmctrl", "-ir", wid, "-e", "0,-1,-1,540,440")
    wait.until(lambda _: geometry(wid)[2:] == (540, 440), "Window did not resize")
    wait.until(lambda d: d.execute_script("return [innerWidth, innerHeight]") == [540, 440],
               "WebKit did not lay out the resized window")
    click(control("Maximize"))
    control("Restore")
    wait.until(lambda _: "MAXIMIZED_VERT" in command("xprop", "-id", wid, "_NET_WM_STATE"))
    # Change state externally and confirm the accessible control follows it.
    command("wmctrl", "-ir", wid, "-b", "remove,maximized_vert,maximized_horz")
    control("Maximize")
    command("wmctrl", "-ir", wid, "-b", "add,maximized_vert,maximized_horz")
    click(control("Restore"))
    control("Maximize")
    click(control("Minimize"))
    wait.until(lambda _: "Iconic" in command("xprop", "-id", wid, "WM_STATE"))
    command("wmctrl", "-ia", wid)
    wait.until(lambda _: "Normal" in command("xprop", "-id", wid, "WM_STATE"))
    command("wmctrl", "-ir", wid, "-e", f"0,-1,-1,{width},{height}")

    wait.until(lambda d: d.execute_script("return [innerWidth, innerHeight]") == [width, height],
               "WebKit did not return to its original size")

    # A real, read-only Tauri operation outside the capability must be rejected.
    rejection = driver.execute_async_script("""
      const done = arguments[arguments.length - 1];
      window.__TAURI_INTERNALS__.invoke("plugin:window|is_always_on_top", {label: "main"})
        .then(() => done("allowed"), e => done(String(e)));
    """)
    assert "not allowed" in rejection.lower() or "denied" in rejection.lower(), rejection

    # Use physical keys so the same path covers WebKit's default shortcuts.
    # Keycode 76 is the physical F10 key on Xvfb's standard XKB keyboard.
    # Symbol lookup can synthesize Alt+F10 on Ubuntu 26.04.
    command("xdotool", "key", "76")
    wait.until(lambda d: d.switch_to.active_element.text == "About lets-see")
    command("xdotool", "key", "Return")
    wait.until(conditions.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open]")))
    command("xdotool", "key", "Escape")
    wait.until(lambda d: d.switch_to.active_element.tag_name == "summary")

    button = (By.CSS_SELECTOR, ".check button")
    status = (By.CSS_SELECTOR, ".check [role=status]")
    click(wait.until(conditions.element_to_be_clickable(button)))
    wait.until(conditions.text_to_be_present_in_element(status, "UI interaction confirmed."))
    Path("desktop-smoke.png").write_bytes(driver.get_screenshot_as_png())
    click(driver.find_element(*button))
    wait.until(conditions.text_to_be_present_in_element(status, "Ready to test."))

    # Send the final click from X11; the webview goes away during this action.
    click(control("Close window"))
    wait.until(lambda _: wid not in window_ids(), "Close left the native window open")


def test_bundled_app():
    app = Path("src-tauri/target/release/lets-see").resolve(strict=True)
    options = ArgOptions()
    options.set_capability("webkitgtk:browserOptions", {"binary": str(app)})
    service = Service(executable_path="/usr/bin/WebKitWebDriver")
    service.start()
    try:
        with webdriver.Remote(command_executor=service.service_url, options=options) as driver:
            try:
                check_window(driver)
            except Exception:
                print("X11 clients at failure:", command("wmctrl", "-lpG"), flush=True)
                print(command("xwininfo", "-root", "-tree"), flush=True)
                raise
    finally:
        service.stop()


if __name__ == "__main__":
    # Openbox signals when startup and initial client management are complete.
    # Starting WebKit concurrently can race the first map of the GTK window.
    with tempfile.TemporaryDirectory() as temp:
        ready = Path(temp, "openbox-ready")
        with subprocess.Popen(["openbox", "--sm-disable", "--startup",
                               "touch " + shlex.quote(str(ready))]) as wm:
            try:
                WebDriverWait(wm, 15).until(lambda p: ready.exists() or p.poll() is not None,
                                            "Openbox did not finish startup")
                if wm.poll() is not None:
                    raise RuntimeError("Openbox exited during startup")
                test_bundled_app()
            finally:
                wm.terminate()
