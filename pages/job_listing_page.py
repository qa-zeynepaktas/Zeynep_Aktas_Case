from __future__ import annotations

import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import settings
from pages.base_page import BasePage


class JobListingPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────

    _LOCATION_FILTER_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'filter-button-wrapper')"
        " and contains(@aria-label,'Location:')"
        " and not(contains(@aria-label,'type'))]",
    )
    _LOCATION_OPTION_ISTANBUL = (
        By.XPATH,
        "//div[contains(@class,'filter-popup')]"
        "//a[contains(@class,'category-link')"
        " and normalize-space(text())='Istanbul, Turkiye']",
    )
    _DEPARTMENT_FILTER_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'filter-button-wrapper')"
        " and contains("
        "translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')"
        ",'quality')]",
    )
    _JOB_CARDS = (By.CSS_SELECTOR, "div.posting")
    _JOB_TITLE = (By.CSS_SELECTOR, "h5[data-qa='posting-name'], h5")
    _JOB_LOCATION = (By.CSS_SELECTOR, "span.sort-by-location")
    _TEAM_GROUP_HEADING = (By.CSS_SELECTOR, "div.posting-category-title")
    _APPLY_BUTTON = (By.CSS_SELECTOR, "div[data-qa='btn-apply'] a, a.posting-btn-submit")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    # ── Filter helpers ────────────────────────────────────────────────────────

    def filter_by_location(self, location: str = "Istanbul, Turkiye") -> None:
        btn = self.find(self._LOCATION_FILTER_BUTTON)
        self.scroll_to_element(btn)
        self._driver.execute_script("arguments[0].click();", btn)
        time.sleep(1)
        option = self._wait.until(
            EC.presence_of_element_located(self._LOCATION_OPTION_ISTANBUL),
            message=f"Location option '{location}' not found in dropdown.",
        )
        self.scroll_to_element(option)
        self._driver.execute_script("arguments[0].click();", option)
        time.sleep(1)

    def is_department_preselected(self, department: str = "Quality Assurance") -> bool:
        return self.is_visible(self._DEPARTMENT_FILTER_BUTTON, timeout=10)

    def wait_for_jobs_to_load(self) -> None:
        try:
            WebDriverWait(self._driver, settings.EXPLICIT_WAIT).until(
                EC.presence_of_element_located(self._JOB_CARDS)
            )
        except TimeoutException:
            pass

    # ── Job card data ─────────────────────────────────────────────────────────

    def get_team_group_heading(self) -> str:
        return self.find(self._TEAM_GROUP_HEADING).text.strip()

    def get_job_cards(self) -> list[dict[str, str]]:
        self.scroll_to_bottom()
        time.sleep(0.5)
        self._driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.5)

        team_heading = ""
        try:
            team_heading = self.find(self._TEAM_GROUP_HEADING).text.strip()
        except Exception:
            pass

        cards = self.find_all(self._JOB_CARDS)
        results: list[dict[str, str]] = []
        for card in cards:
            self.scroll_to_element(card)
            try:
                WebDriverWait(self._driver, 5).until(
                    lambda d, c=card: c.find_element(*self._JOB_TITLE).text.strip() != ""
                )
            except Exception:
                pass
            try:
                title = card.find_element(*self._JOB_TITLE).text.strip()
            except Exception:
                title = ""
            try:
                location = card.find_element(*self._JOB_LOCATION).text.strip()
            except Exception:
                location = ""
            results.append({"title": title, "location": location, "team": team_heading})

        return results

    def is_jobs_list_present(self) -> bool:
        return self.is_visible(self._JOB_CARDS)

    # ── Apply ─────────────────────────────────────────────────────────────────

    def click_apply_on_first_job(self) -> None:
        cards = self.find_all(self._JOB_CARDS)
        if not cards:
            raise AssertionError("No job cards found to click 'Apply'.")
        first_card = cards[0]
        self.scroll_to_element(first_card)
        apply_btn = first_card.find_element(*self._APPLY_BUTTON)
        self._driver.execute_script("arguments[0].click();", apply_btn)

    def is_lever_page_opened(self) -> bool:
        try:
            self._wait.until(EC.url_contains("jobs.lever.co/insiderone/"))
            return True
        except TimeoutException:
            return False
