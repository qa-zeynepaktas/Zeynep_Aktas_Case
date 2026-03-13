from __future__ import annotations

import subprocess
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from config.settings import settings


def _resolve_chromedriver(raw_path: str) -> str:
    p = Path(raw_path)
    if p.suffix.lower() in (".exe", "") and p.name.startswith("chromedriver"):
        return raw_path
   
    parent = p.parent
    for candidate in ("chromedriver.exe", "chromedriver"):
        exe = parent / candidate
        if exe.exists():
            return str(exe)
    raise FileNotFoundError(
        f"chromedriver executable not found in {parent}. "
        f"webdriver-manager returned: {raw_path}"
    )


class DriverFactory:
    @staticmethod
    def get_driver(
        browser: str | None = None,
        headless: bool | None = None,
    ) -> webdriver.Remote:

        browser = (browser or settings.DEFAULT_BROWSER).lower()
        headless = headless if headless is not None else settings.HEADLESS

        if browser == "chrome":
            return DriverFactory._chrome(headless)
        if browser == "firefox":
            return DriverFactory._firefox(headless)

        raise ValueError(
            f"Unsupported browser: '{browser}'. Choose 'chrome' or 'firefox'."
        )

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _chrome(headless: bool) -> webdriver.Chrome:
        options = ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-infobars")
        options.add_argument("--disable-extensions")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--log-level=3")
        options.add_argument("--silent")
        options.add_argument("--disable-logging")
        options.add_argument("--disable-usb-keyboard-detect")
        options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        options.add_experimental_option("useAutomationExtension", False)

        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1920,1080")

        service = ChromeService(
            _resolve_chromedriver(ChromeDriverManager().install()),
            log_output=subprocess.DEVNULL,
        )
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_page_load_timeout(settings.PAGE_LOAD_TIMEOUT)
        return driver

    @staticmethod
    def _firefox(headless: bool) -> webdriver.Firefox:
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
            options.add_argument("--width=1920")
            options.add_argument("--height=1080")

        service = FirefoxService(
            GeckoDriverManager().install(),
            log_output=subprocess.DEVNULL,
        )
        driver = webdriver.Firefox(service=service, options=options)
        driver.maximize_window()
        driver.set_page_load_timeout(settings.PAGE_LOAD_TIMEOUT)
        return driver
