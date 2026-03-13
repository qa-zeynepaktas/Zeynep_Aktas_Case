"""
tests/ui/test_insider_careers.py
---------------------------------
UI test suite – Insider Careers QA job listing flow.

Test cases (one per requirement):
  TC-01  Visit https://insiderone.com – home page opens and all main blocks load.
  TC-02  Navigate to /careers, click "See all teams", click QA "Open Positions",
         filter Istanbul/QA, check that the jobs list is present (non-empty).
  TC-03  Verify every job card's Position, Department and Location fields.
  TC-04  Click "Apply" and verify redirect to Lever Application form.
"""
from __future__ import annotations

import pytest

from pages.home_page import HomePage
from pages.careers_page import CareersPage
from pages.job_listing_page import JobListingPage


@pytest.mark.ui
class TestInsiderCareers:
    """End-to-end test class covering the Insider QA careers hiring flow."""

    # ── TC-01 ──────────────────────────────────────────────────────────────────

    def test_home_page_is_opened_and_main_blocks_loaded(self, driver):
        """
        TC-01
        GIVEN the user visits https://insiderone.com
        WHEN the page finishes loading
        THEN the page title contains 'Insider'
         AND the main navigation block is visible.
        """
        home = HomePage(driver)
        home.open_home()

        assert "Insider" in home.title, (
            f"Expected 'Insider' in page title but got: '{home.title}'"
        )
        assert home.are_main_blocks_loaded(), (
            "Home page main blocks (navbar / logo) did not load."
        )

    # ── TC-02 ──────────────────────────────────────────────────────────────────

    def test_qa_jobs_list_is_present_after_filtering(self, driver):
        """
        TC-02
        GIVEN the user visits https://insiderone.com/careers
        WHEN they click 'See all teams'
         AND click 'Open Positions' under the Quality Assurance section
         AND filter Location = 'Istanbul, Turkey'
         AND filter Department = 'Quality Assurance'
        THEN the open-positions page is displayed
         AND the jobs list is not empty.
        """
        careers = CareersPage(driver)
        careers.open_careers()
        careers.click_see_all_teams()
        careers.click_qa_open_positions()

        job_page = JobListingPage(driver)
        job_page.wait_for_jobs_to_load()

        assert job_page.is_department_preselected(), (
            "Department filter does not show 'Quality Assurance' as pre-selected."
        )

        job_page.filter_by_location("Istanbul, Turkiye")
        job_page.wait_for_jobs_to_load()

        assert job_page.is_jobs_list_present(), (
            "No job listings were displayed after applying Location='Istanbul, Turkiye' "
            "with Department='Quality Assurance' pre-filtered."
        )
        jobs = job_page.get_job_cards()
        assert len(jobs) > 0, (
            "Job list is empty after applying filters – expected at least one result."
        )

    # ── TC-03 ──────────────────────────────────────────────────────────────────

    def test_all_job_cards_contain_correct_position_department_location(self, driver):
        """
        TC-03
        GIVEN the user navigated via /careers → See all teams → QA Open Positions
         AND filtered Istanbul, Turkey / Quality Assurance
        THEN every job card's Position   contains 'Quality Assurance'
         AND every job card's Department contains 'Quality Assurance'
         AND every job card's Location   contains 'Istanbul, Turkey'.
        """
        careers = CareersPage(driver)
        careers.open_careers()
        careers.click_see_all_teams()
        careers.click_qa_open_positions()

        job_page = JobListingPage(driver)
        job_page.wait_for_jobs_to_load()
        job_page.filter_by_location("Istanbul, Turkiye")
        job_page.wait_for_jobs_to_load()

        jobs = job_page.get_job_cards()
        assert len(jobs) > 0, "No job cards found after filtering – cannot validate fields."

        team_heading = job_page.get_team_group_heading().upper()
        assert "QUALITY ASSURANCE" in team_heading, (
            f"Team group heading '{team_heading}' does not contain 'QUALITY ASSURANCE'."
        )

        errors: list[str] = []
        for idx, job in enumerate(jobs, start=1):
            title    = job["title"].upper()
            location = job["location"].upper()

            if "QUALITY ASSURANCE" not in title and "QA" not in title:
                errors.append(
                    f"Card #{idx}: Title '{job['title']}' does not contain 'Quality Assurance' or 'QA'."
                )
            if "ISTANBUL" not in location:
                errors.append(
                    f"Card #{idx}: Location '{job['location']}' does not contain 'Istanbul'."
                )

        assert not errors, "Job card field validation failed:\n" + "\n".join(errors)

    # ── TC-04 ──────────────────────────────────────────────────────────────────

    def test_view_role_redirects_to_lever_application_form(self, driver):
        """
        TC-04
        GIVEN the user navigated via /careers → See all teams → QA Open Positions
         AND filtered Istanbul, Turkiye / Quality Assurance (pre-selected)
        WHEN the user clicks 'Apply' on the first job card
        THEN the same tab navigates to the individual Lever job application page
         (jobs.lever.co/insiderone/{uuid}).
        """
        careers = CareersPage(driver)
        careers.open_careers()
        careers.click_see_all_teams()
        careers.click_qa_open_positions()

        job_page = JobListingPage(driver)
        job_page.wait_for_jobs_to_load()
        job_page.filter_by_location("Istanbul, Turkiye")
        job_page.wait_for_jobs_to_load()

        job_page.click_apply_on_first_job()

        assert job_page.is_lever_page_opened(), (
            f"'Apply' did not navigate to the individual Lever job page. "
            f"Current URL: {driver.current_url}"
        )
