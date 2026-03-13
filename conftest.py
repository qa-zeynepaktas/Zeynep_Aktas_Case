"""
conftest.py
-----------
Shared pytest fixtures and hooks for the entire test suite.

Command-line options
--------------------
--browser   chrome | firefox  (default: value of settings.DEFAULT_BROWSER)
--headless  flag – run without a GUI
"""
from __future__ import annotations

import datetime
from pathlib import Path

import pytest

from config.settings import settings
from drivers.driver_factory import DriverFactory

# ── CLI options ───────────────────────────────────────────────────────────────

def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--browser",
        action="store",
        default=settings.DEFAULT_BROWSER,
        help="Browser to run tests in: chrome | firefox",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=settings.HEADLESS,
        help="Run browser in headless mode",
    )


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def browser_name(request: pytest.FixtureRequest) -> str:
    return request.config.getoption("--browser").lower()


@pytest.fixture(scope="session")
def headless(request: pytest.FixtureRequest) -> bool:
    return request.config.getoption("--headless")


SCREENSHOTS_DIR = Path(__file__).resolve().parent / "screenshots"

_active_drivers: dict[str, object] = {}


@pytest.fixture()
def driver(request: pytest.FixtureRequest, browser_name: str, headless: bool):
    """
    Function-scoped WebDriver fixture.
    Takes a screenshot on failure, then quits.
    """
    _driver = DriverFactory.get_driver(browser=browser_name, headless=headless)
    _active_drivers[request.node.nodeid] = _driver
    yield _driver
    _active_drivers.pop(request.node.nodeid, None)
    _driver.quit()


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    """Take a screenshot when a test's *call* phase fails."""
    if report.when != "call" or not report.failed:
        return
    driver = _active_drivers.get(report.nodeid)
    if driver is None:
        return
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = report.nodeid.replace("/", "_").replace("\\", "_").replace("::", "__")
    screenshot_path = SCREENSHOTS_DIR / f"FAILED_{safe_name}_{timestamp}.png"
    driver.save_screenshot(str(screenshot_path))
    print(f"\nScreenshot saved: {screenshot_path}")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a screenshot automatically on test failure."""
    outcome = yield
    result = outcome.get_result()

    if result.when == "call" and result.failed:
        _driver = item.funcargs.get("driver")
        if _driver:
            try:
                import datetime
                test_name = item.nodeid.replace("/", "_").replace("::", "__").replace(" ", "_")
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filepath = settings.SCREENSHOTS_DIR / f"FAILED_{test_name}_{timestamp}.png"
                settings.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
                _driver.save_screenshot(str(filepath))
            except Exception:
                pass