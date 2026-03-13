from __future__ import annotations

import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent


class Settings:
    # ── URLs ──────────────────────────────────────────────────────────────────
    BASE_URL: str =  "https://insiderone.com"
    PETSTORE_BASE_URL: str =  "https://petstore.swagger.io/v2"
    N11_BASE_URL: str =  "https://www.n11.com"

    # ── Browser ───────────────────────────────────────────────────────────────
    DEFAULT_BROWSER: str = "chrome"
    HEADLESS: bool = False

    # ── Timeouts ──────────────────────────────────────────────────────────────
    PAGE_LOAD_TIMEOUT: int = 30
    EXPLICIT_WAIT: int = 20

settings = Settings()
