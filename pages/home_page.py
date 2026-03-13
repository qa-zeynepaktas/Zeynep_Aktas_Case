from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class HomePage(BasePage):
    URL = "https://insiderone.com"

    # ── Locators ──────────────────────────────────────────────────────────────
    _NAVBAR = (By.CSS_SELECTOR, "nav")
    _NAV_COMPANY = (By.XPATH, "//a[contains(text(),'Company')]")
    _NAV_CAREERS = (By.XPATH, "//a[normalize-space()='Careers']")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    def open_home(self) -> "HomePage":
        self.open(self.URL)
        self.accept_cookies_if_present()
        return self

    # ── Assertions helpers ────────────────────────────────────────────────────

    def are_main_blocks_loaded(self) -> bool:
        return self.is_visible(self._NAVBAR)

    # ── Navigation ────────────────────────────────────────────────────────────

    def navigate_to_careers_via_menu(self) -> None:
        from selenium.webdriver.common.action_chains import ActionChains

        company_link = self.find(self._NAV_COMPANY)
        ActionChains(self._driver).move_to_element(company_link).perform()
        self.click(self._NAV_CAREERS)
