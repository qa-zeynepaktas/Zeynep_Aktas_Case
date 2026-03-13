# Zeynep Aktaş – Insider QA Engineer Assessment

1. **UI Test Automation** – Insider careers page (Selenium + Python, POM pattern)
2. **Load Test** – n11.com search module (Locust)
3. **API Test** – Petstore Swagger CRUD operations (pytest + requests)

---

## Project Structure

```
Zeynep_Aktas_Insider_Test_Case/
├── config/
│   ├── __init__.py
│   └── settings.py              # Central config
├── drivers/
│   ├── __init__.py
│   └── driver_factory.py        # WebDriver factory (Chrome / Firefox)
├── pages/                       # Page Object Model
│   ├── __init__.py
│   ├── base_page.py
│   ├── home_page.py
│   ├── careers_page.py
│   └── job_listing_page.py
├── tests/
│   ├── ui/
│   │   ├── __init__.py
│   │   └── test_insider_careers.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── test_petstore_pet.py
│   └── load/
│       ├── __init__.py
│       └── locustfile.py
├── conftest.py                  # pytest fixtures & hooks
├── pytest.ini
└── requirements.txt
```

---

## Prerequisites

- Python 3.10+
- Google Chrome and/or Mozilla Firefox installed


---

## Installation

```bash
pip install -r requirements.txt
```

---

## Running Tests

### UI Tests

```bash
# Chrome (default)
pytest tests/ui/ --browser=chrome

# Firefox
pytest tests/ui/ --browser=firefox

# Headless Chrome
pytest tests/ui/ --browser=chrome --headless
```

### API Tests

```bash
pytest tests/api/
```

### Load Tests (Locust)

```bash
# Web UI mode  (open http://localhost:8089)
locust -f tests/load/locustfile.py

# Headless / CI mode – 1 user, 60 s
locust -f tests/load/locustfile.py --headless -u 1 -r 1 --run-time 60s
```

---

## Configuration

Key variables:

| Variable | Default | Description |
|---|---|---|
| `BASE_URL` | `https://insiderone.com` | Insider base URL |
| `PETSTORE_BASE_URL` | `https://petstore.swagger.io/v2` | Petstore API base |
| `N11_BASE_URL` | `https://www.n11.com` | n11 load test target |
| `DEFAULT_BROWSER` | `chrome` | `chrome` or `firefox` |
| `HEADLESS` | `false` | Run browser without UI |
| `EXPLICIT_WAIT` | `20` | Selenium explicit wait (s) |
| `PAGE_LOAD_TIMEOUT` | `30` | Page load timeout (s) |

---

## Failure Screenshots

When any UI test fails, a screenshot of the browser at the moment of failure is automatically saved to the `screenshots/` folder at the project root.

**File naming format:**
```
screenshots/FAILED_<test_module>__<test_name>_<YYYYMMDD_HHMMSS>.png
```


---
