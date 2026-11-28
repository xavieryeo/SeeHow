"""Exercise the bundled Tauri UI using Ubuntu's WebKitGTK driver."""
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.webkitgtk.service import Service


def main():
    app = Path("src-tauri/target/release/lets-see").resolve(strict=True)
    options = ArgOptions()
    options.set_capability("webkitgtk:browserOptions", {"binary": str(app)})

    service = Service(executable_path="/usr/bin/WebKitWebDriver")
    service.start()
    try:
        with webdriver.Remote(command_executor=service.service_url, options=options) as driver:
            wait = WebDriverWait(driver, 20)
            button = (By.TAG_NAME, "button")
            status = (By.CSS_SELECTOR, '[role="status"]')

            wait.until(conditions.text_to_be_present_in_element(status, "Ready to test."))
            wait.until(conditions.element_to_be_clickable(button)).click()
            wait.until(conditions.text_to_be_present_in_element(status, "UI interaction confirmed."))
            wait.until(conditions.text_to_be_present_in_element(button, "Reset check"))
            Path("desktop-smoke.png").write_bytes(driver.get_screenshot_as_png())
            driver.find_element(*button).click()
            wait.until(conditions.text_to_be_present_in_element(status, "Ready to test."))
            wait.until(conditions.text_to_be_present_in_element(button, "Run UI check"))
    finally:
        service.stop()


if __name__ == "__main__":
    main()
