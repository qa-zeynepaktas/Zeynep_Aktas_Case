from __future__ import annotations

import re

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class CareersPage(BasePage):
    URL = "https://insiderone.com/careers"

    # ── Locators ──────────────────────────────────────────────────────────────
    _TEAMS_SECTION = (By.XPATH, "//*[contains(text(),'Teams') or contains(text(),'teams')]")
    _LOCATIONS_SECTION = (By.XPATH, "//*[contains(text(),'Location') or contains(text(),'location')]")
    _LIFE_AT_INSIDER_SECTION = (By.XPATH, "//*[contains(text(),'Life at Insider')]")

    _SEE_ALL_TEAMS_BUTTON = (
        By.XPATH,
        "//*[self::a or self::button][contains(normalize-space(.), 'See all teams')]",
    )
    _QA_OPEN_POSITIONS_LINK = (
        By.XPATH,
        "//a[contains(@href, 'insiderone?team=Quality%20Assurance') or "
        "contains(@href, 'insiderone?team=Quality+Assurance')]",
    )

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    def open_careers(self) -> "CareersPage":
        self.open(self.URL)
        self.accept_cookies_if_present()
        return self

    # ── Navigation ────────────────────────────────────────────────────────────

    def click_see_all_teams(self) -> None:
        element = self.find(self._SEE_ALL_TEAMS_BUTTON)
        self.scroll_to_element(element)
        self._driver.execute_script("arguments[0].click();", element)

    def click_qa_open_positions(self) -> None:
        element = self.find(self._QA_OPEN_POSITIONS_LINK)
        self.scroll_to_element(element)

        def _positions_loaded(driver):
            try:
                el = driver.find_element(*self._QA_OPEN_POSITIONS_LINK)
                text = el.text.strip()
                match = re.search(r'(\d+)', text)
                if match:
                    return int(match.group(1)) > 0
                return bool(text)
            except Exception:
                return False

        self._wait.until(_positions_loaded)

        element = self.find(self._QA_OPEN_POSITIONS_LINK)
        self.scroll_to_element(element)
        self._driver.execute_script("arguments[0].click();", element)
