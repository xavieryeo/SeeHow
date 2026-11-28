"""Check the bundled WebKitGTK application under an X11 window manager."""
import subprocess
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.webkitgtk.service import Service


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def window_id():
    for line in command("wmctrl", "-l").splitlines():
        if line.split(maxsplit=3)[-1] == "lets-see":
            return line.split()[0]
    return None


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
    wid = wait.until(lambda _: window_id())
    # A double-click should maximize without starting a move.
    command("xdotool", "mousemove", "--window", wid, "250", "18", "click", "--repeat", "2", "1")
    control("Restore").click()
    control("Maximize")
    # Drag the actual title area with the system pointer, then resize from the WM.
    x, y, width, height = geometry(wid)
    center = driver.find_element(By.CSS_SELECTOR, ".window-title").rect
    command("xdotool", "mousemove", "--window", wid, str(int(center["x"] + center["width"]/2)),
            str(int(center["y"] + center["height"]/2)), "mousedown", "1", "sleep", "0.3",
            "mousemove_relative", "--", "8", "3", "sleep", "0.3",
            "mousemove_relative", "--", "45", "30", "sleep", "0.1", "mouseup", "1")
    wait.until(lambda _: geometry(wid)[:2] != (x, y), "Title drag did not move the window")
    command("wmctrl", "-ir", wid, "-e", "0,-1,-1,540,440")
    wait.until(lambda _: geometry(wid)[2:] == (540, 440), "Window did not resize")
    wait.until(lambda d: d.execute_script("return [innerWidth, innerHeight]") == [540, 440],
               "WebKit did not lay out the resized window")
    control("Maximize").click()
    control("Restore")
    wait.until(lambda _: "MAXIMIZED_VERT" in command("xprop", "-id", wid, "_NET_WM_STATE"))
    # Change state externally and confirm the accessible control follows it.
    command("wmctrl", "-ir", wid, "-b", "remove,maximized_vert,maximized_horz")
    control("Maximize")
    command("wmctrl", "-ir", wid, "-b", "add,maximized_vert,maximized_horz")
    control("Restore").click()
    control("Maximize")
    control("Minimize").click()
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
    command("xdotool", "key", "F10")
    wait.until(lambda d: d.switch_to.active_element.text == "About lets-see")
    command("xdotool", "key", "Return")
    wait.until(conditions.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open]")))
    command("xdotool", "key", "Escape")
    wait.until(lambda d: d.switch_to.active_element.tag_name == "summary")

    button = (By.CSS_SELECTOR, ".check button")
    status = (By.CSS_SELECTOR, ".check [role=status]")
    wait.until(conditions.element_to_be_clickable(button)).click()
    wait.until(conditions.text_to_be_present_in_element(status, "UI interaction confirmed."))
    Path("desktop-smoke.png").write_bytes(driver.get_screenshot_as_png())
    driver.find_element(*button).click()
    wait.until(conditions.text_to_be_present_in_element(status, "Ready to test."))

    # Send the final click from X11; the webview goes away during this action.
    close = control("Close window").rect
    command("xdotool", "mousemove", "--window", wid, str(int(close["x"] + close["width"]/2)),
            str(int(close["y"] + close["height"]/2)), "click", "1")
    wait.until(lambda _: window_id() is None, "Close left the native window open")


def main():
    app = Path("src-tauri/target/release/lets-see").resolve(strict=True)
    options = ArgOptions()
    options.set_capability("webkitgtk:browserOptions", {"binary": str(app)})
    service = Service(executable_path="/usr/bin/WebKitWebDriver")
    service.start()
    try:
        with webdriver.Remote(command_executor=service.service_url, options=options) as driver:
            check_window(driver)
    finally:
        service.stop()


if __name__ == "__main__":
    main()
