from __future__ import annotations

import datetime
from pathlib import Path

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import settings


class BasePage:
    def __init__(self, driver: WebDriver) -> None:
        self._driver = driver
        self._wait = WebDriverWait(driver, settings.EXPLICIT_WAIT)

    # ── Navigation ────────────────────────────────────────────────────────────

    def open(self, url: str) -> None:
        self._driver.get(url)

    @property
    def title(self) -> str:
        return self._driver.title

    @property
    def current_url(self) -> str:
        return self._driver.current_url

    # ── Element helpers ───────────────────────────────────────────────────────

    def find(self, locator: tuple[str, str]) -> WebElement:
        return self._wait.until(
            EC.presence_of_element_located(locator),
            message=f"Element not found: {locator}",
        )

    def find_all(self, locator: tuple[str, str]) -> list[WebElement]:
        self._wait.until(
            EC.presence_of_element_located(locator),
            message=f"No elements found: {locator}",
        )
        return self._driver.find_elements(*locator)

    def click(self, locator: tuple[str, str]) -> None:
        element = self._wait.until(
            EC.element_to_be_clickable(locator),
            message=f"Element not clickable: {locator}",
        )
        element.click()

    def is_visible(self, locator: tuple[str, str], timeout: int | None = None) -> bool:
        try:
            wait = WebDriverWait(self._driver, timeout or settings.EXPLICIT_WAIT)
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def scroll_to_element(self, element: WebElement) -> None:
        self._driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)

    def scroll_to_bottom(self) -> None:
        self._driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    # ── Cookie / overlay helpers ───────────────────────────────────────────────

    def accept_cookies_if_present(
        self,
        locator: tuple[str, str] = (By.ID, "wt-cli-accept-all-btn"),
        timeout: int = 5,
    ) -> None:
        try:
            btn = WebDriverWait(self._driver, timeout).until(
                EC.element_to_be_clickable(locator)
            )
            btn.click()
        except TimeoutException:
            pass
