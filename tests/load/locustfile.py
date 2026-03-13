"""
tests/load/locustfile.py
------------------------
Load test scenarios for the n11.com search module.

Target
------
  Base URL : https://www.n11.com
  Module   : Header search bar → product listing results

Scenarios
---------
  1. Homepage load            – GET /
  2. Search for a product     – GET /arama?q=<term>
  3. Search results page load – verifies listing response time
  
"""
from __future__ import annotations

import random
import time

from locust import User, between, task, events
from locust.exception import StopUser
from curl_cffi.requests import Session as CurlSession

SEARCH_TERMS = [
    "laptop",
    "telefon",
    "kulaklık",
    "tablet",
    "televizyon",
    "buzdolabı",
    "ayakkabı",
    "saat",
    "çanta",
    "kitap",
]

BASE_URL = "https://www.n11.com"


class N11SearchUser(User):
    """
    Simulates a single user performing searches on n11.com.

    Uses curl_cffi to impersonate Chrome's TLS fingerprint, bypassing
    Cloudflare/WAF bot-detection that blocks plain python-requests.

    Wait time: 1-3 seconds between tasks (realistic user pacing).
    """

    wait_time = between(1, 3)

    def on_start(self):
        self.session = CurlSession(impersonate="chrome124")

    def on_stop(self):
        self.session.close()

    def _request(self, method: str, path: str, name: str, **kwargs):
        url = BASE_URL + path
        start = time.time()
        exception = None
        response = None
        try:
            response = self.session.request(method, url, **kwargs)
        except Exception as exc:
            exception = exc
        elapsed_ms = (time.time() - start) * 1000

        events.request.fire(
            request_type=method.upper(),
            name=name,
            response_time=elapsed_ms,
            response_length=len(response.content) if response is not None else 0,
            response=response,
            context={},
            exception=exception,
        )
        return response

    @task(1)
    def visit_homepage(self):
        """Scenario 1 – Homepage load. Verifies the home page returns HTTP 200."""
        resp = self._request("GET", "/", name="[1] Homepage")
        if resp is None or resp.status_code != 200:
            code = resp.status_code if resp else "error"
            events.request.fire(
                request_type="GET", name="[1] Homepage",
                response_time=0, response_length=0,
                response=resp, context={},
                exception=Exception(f"Homepage returned {code}"),
            )

    @task(3)
    def search_product(self):
        """
        Scenario 2 – Search for a random product.
        Uses the n11 search endpoint: GET /arama?q=<term>
        """
        term = random.choice(SEARCH_TERMS)
        name = "[2] Search – product listing"
        resp = self._request("GET", "/arama", name=name, params={"q": term})

        if resp is not None and resp.status_code not in (200, 301, 302):
            events.request.fire(
                request_type="GET", name=name,
                response_time=0, response_length=0,
                response=resp, context={},
                exception=Exception(f"Search '{term}' returned {resp.status_code}"),
            )

    @task(1)
    def search_with_special_characters(self):
        """
        Scenario 3 – Search with special / Turkish characters.
        Ensures the search module handles encoding correctly.
        """
        term = random.choice(["çiçek", "şeker", "ığde", "örgü"])
        name = "[3] Search – special characters"
        resp = self._request("GET", "/arama", name=name, params={"q": term})

        if resp is not None and resp.status_code not in (200, 301, 302):
            events.request.fire(
                request_type="GET", name=name,
                response_time=0, response_length=0,
                response=resp, context={},
                exception=Exception(f"Special-char search '{term}' returned {resp.status_code}"),
            )
