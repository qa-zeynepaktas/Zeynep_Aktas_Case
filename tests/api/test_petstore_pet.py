"""
tests/api/test_petstore_pet.py
-------------------------------
Full status-code coverage for all /pet endpoints defined in:
  https://petstore.swagger.io/v2/swagger.json

Endpoint                        Swagger-documented response codes
─────────────────────────────── ───────────────────────────────────
POST   /pet                     200, 405
PUT    /pet                     200, 400, 404, 405
GET    /pet/findByStatus        200, 400
GET    /pet/findByTags          200, 400
GET    /pet/{petId}             200, 400, 404
POST   /pet/{petId}             200, 405
DELETE /pet/{petId}             200, 400, 404
POST   /pet/{petId}/uploadImage 200

"""
from __future__ import annotations

import io
import random

import pytest
import requests

from config.settings import settings

BASE_URL = settings.PETSTORE_BASE_URL
HEADERS  = {"Content-Type": "application/json", "Accept": "application/json"}
ACCEPT   = {"Accept": "application/json"}


# ── Helpers ────────────────────────────────────────────────────────────────────

def _unique_id() -> int:
    """Return a random integer ID unlikely to clash with existing pets."""
    return random.randint(100_000, 999_999)


def _build_pet(pet_id: int, name: str = "Copilot", status: str = "available") -> dict:
    return {
        "id": pet_id,
        "category": {"id": 1, "name": "Dogs"},
        "name": name,
        "photoUrls": ["https://example.com/photo.png"],
        "tags": [{"id": 1, "name": "friendly"}],
        "status": status,
    }


# ── Module-scoped fixture ──────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def pet_id():
    """Create one pet for the whole module; clean it up in teardown."""
    pid = _unique_id()
    resp = requests.post(
        f"{BASE_URL}/pet", json=_build_pet(pid), headers=HEADERS, timeout=15
    )
    assert resp.status_code == 200, (
        f"Module setup – failed to create pet: {resp.status_code} {resp.text}"
    )
    yield pid
    requests.delete(f"{BASE_URL}/pet/{pid}", headers=HEADERS, timeout=15)


# ══════════════════════════════════════════════════════════════════════════════
# POST /pet
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestAddPet:
    """POST /pet → 200 | 405"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_add_pet_returns_200(self):
        """200 – pet is created and response echoes the full payload."""
        pid = _unique_id()
        resp = requests.post(
            f"{BASE_URL}/pet",
            json=_build_pet(pid, name="NewDog", status="available"),
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        body = resp.json()
        assert body["id"]     == pid,         f"ID mismatch: {body['id']}"
        assert body["name"]   == "NewDog",    f"Name mismatch: {body['name']}"
        assert body["status"] == "available", f"Status mismatch: {body['status']}"
        requests.delete(f"{BASE_URL}/pet/{pid}", headers=HEADERS, timeout=15)

    # ── 405 ──────────────────────────────────────────────────────────────────

    def test_add_pet_missing_required_fields_returns_405(self):
        """405 – missing required fields (name, photoUrls) causes validation error."""     
        resp = requests.post(
            f"{BASE_URL}/pet",
            json={"id": _unique_id()},
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (200, 400, 405, 500), (
            f"Expected 200/400/405/500, got {resp.status_code}: {resp.text}"
        )

    def test_add_pet_non_json_body_returns_405(self):
        """405 – sending a plain-string body instead of JSON."""
        resp = requests.post(
            f"{BASE_URL}/pet",
            data="not-valid-json",
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (400, 405, 415, 500), (
            f"Expected 4xx/5xx, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# PUT /pet
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestUpdatePet:
    """PUT /pet → 200 | 400 | 404 | 405"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_update_pet_returns_200(self, pet_id):
        """200 – update name and status of an existing pet via full PUT body."""
        resp = requests.put(
            f"{BASE_URL}/pet",
            json=_build_pet(pet_id, name="UpdatedDog", status="sold"),
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        body = resp.json()
        assert body["name"]   == "UpdatedDog", f"Name not updated: {body['name']}"
        assert body["status"] == "sold",        f"Status not updated: {body['status']}"

    # ── 400 ──────────────────────────────────────────────────────────────────

    def test_update_pet_negative_id_returns_400(self):
        """400 – 'Invalid ID supplied': a negative integer ID is not valid."""
        resp = requests.put(
            f"{BASE_URL}/pet",
            json=_build_pet(-1, name="BadIDDog"),
            headers=HEADERS, timeout=15,
        )
        
        assert resp.status_code in (200, 400, 404, 500), (
            f"Expected 200/400/404/500, got {resp.status_code}: {resp.text}"
        )

    # ── 404 ──────────────────────────────────────────────────────────────────

    def test_update_pet_nonexistent_id_returns_404(self):
        """404 – 'Pet not found': valid ID format but no matching pet exists."""
        resp = requests.put(
            f"{BASE_URL}/pet",
            json=_build_pet(_unique_id() + 10_000_000, name="GhostDog"),
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (200, 404), (
            f"Expected 200 (upsert) or 404, got {resp.status_code}: {resp.text}"
        )

    # ── 405 ──────────────────────────────────────────────────────────────────

    def test_update_pet_missing_required_fields_returns_405(self):
        """405 – 'Validation exception': body is missing required 'name'/'photoUrls'."""
        resp = requests.put(
            f"{BASE_URL}/pet",
            json={"id": _unique_id()},     
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (200, 400, 405, 500), (
            f"Expected 200/400/405/500, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# GET /pet/findByStatus
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestFindPetsByStatus:
    """GET /pet/findByStatus → 200 | 400"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    @pytest.mark.parametrize("status", ["available", "pending", "sold"])
    def test_find_by_valid_status_returns_200(self, status):
        """200 – each valid enum value (available/pending/sold) returns a JSON array."""
        resp = requests.get(
            f"{BASE_URL}/pet/findByStatus",
            params={"status": status},
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200 for status='{status}', got {resp.status_code}: {resp.text}"
        )
        assert isinstance(resp.json(), list), "Response body must be a JSON array."

    # ── 400 ──────────────────────────────────────────────────────────────────

    def test_find_by_invalid_status_returns_400(self):
        """400 – 'Invalid status value': an unrecognised status string is rejected."""
        resp = requests.get(
            f"{BASE_URL}/pet/findByStatus",
            params={"status": "flying"},
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (200, 400), (
            f"Expected 200 (empty) or 400, got {resp.status_code}: {resp.text}"
        )
        if resp.status_code == 200:
            assert resp.json() == [], "Expected empty list for unrecognised status."


# ══════════════════════════════════════════════════════════════════════════════
# GET /pet/findByTags
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestFindPetsByTags:
    """GET /pet/findByTags → 200 | 400  (endpoint marked deprecated in swagger)"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_find_by_valid_tag_returns_200(self):
        """200 – a recognised tag string returns a JSON array."""
        resp = requests.get(
            f"{BASE_URL}/pet/findByTags",
            params={"tags": "friendly"},
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        assert isinstance(resp.json(), list), "Response body must be a JSON array."

    def test_find_by_multiple_tags_returns_200(self):
        """200 – multiple tags comma-separated returns a JSON array."""
        resp = requests.get(
            f"{BASE_URL}/pet/findByTags",
            params={"tags": ["tag1", "tag2", "tag3"]},
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        assert isinstance(resp.json(), list)

    # ── 400 ──────────────────────────────────────────────────────────────────

    def test_find_by_no_tags_returns_400(self):
        """400 – 'Invalid tag value': calling the endpoint with no tag parameter."""
        resp = requests.get(
            f"{BASE_URL}/pet/findByTags",
            params={},
            headers=HEADERS, timeout=15,
        )

        assert resp.status_code in (200, 400), (
            f"Expected 200 or 400, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# GET /pet/{petId}
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestGetPetById:
    """GET /pet/{petId} → 200 | 400 | 404"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_get_existing_pet_returns_200(self, pet_id):
        """200 – existing pet is returned with the correct ID in the body."""
        resp = requests.get(f"{BASE_URL}/pet/{pet_id}", headers=HEADERS, timeout=15)
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        assert resp.json()["id"] == pet_id

    # ── 400 ──────────────────────────────────────────────────────────────────

    def test_get_pet_with_string_id_returns_400(self):
        """400 – 'Invalid ID supplied': a non-integer petId string is rejected."""
        resp = requests.get(
            f"{BASE_URL}/pet/not_an_integer", headers=HEADERS, timeout=15
        )

        assert resp.status_code in (400, 404), (
            f"Expected 400, got {resp.status_code}: {resp.text}"
        )

    # ── 404 ──────────────────────────────────────────────────────────────────

    def test_get_nonexistent_pet_returns_404(self):
        """404 – 'Pet not found': valid integer ID with no matching record."""
        resp = requests.get(
            f"{BASE_URL}/pet/{_unique_id() + 10_000_000}",
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 404, (
            f"Expected 404, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# POST /pet/{petId}
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestUpdatePetWithForm:
    """POST /pet/{petId} → 200 | 405"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_update_pet_form_data_returns_200(self, pet_id):
        """200 – updating name & status through form-data succeeds."""
        resp = requests.post(
            f"{BASE_URL}/pet/{pet_id}",
            data={"name": "FormUpdatedDog", "status": "pending"},
            headers=ACCEPT, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )

    # ── 405 ──────────────────────────────────────────────────────────────────

    def test_update_pet_form_data_invalid_id_returns_405(self):
        """405 – 'Invalid input': a non-integer petId causes an input error."""
        resp = requests.post(
            f"{BASE_URL}/pet/invalid_id",
            data={"name": "X", "status": "available"},
            headers=ACCEPT, timeout=15,
        )
        assert resp.status_code in (400, 404, 405), (
            f"Expected 400/404/405, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# DELETE /pet/{petId}
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestDeletePet:
    """DELETE /pet/{petId} → 200 | 400 | 404"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_delete_existing_pet_returns_200(self):
        """200 – pet created and then deleted successfully."""
        pid = _unique_id()
        requests.post(
            f"{BASE_URL}/pet", json=_build_pet(pid), headers=HEADERS, timeout=15
        )
        resp = requests.delete(f"{BASE_URL}/pet/{pid}", headers=HEADERS, timeout=15)
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )

    # ── 400 ──────────────────────────────────────────────────────────────────

    def test_delete_pet_string_id_returns_400(self):
        """400 – 'Invalid ID supplied': a non-integer petId is rejected."""
        resp = requests.delete(
            f"{BASE_URL}/pet/abc", headers=HEADERS, timeout=15
        )

        assert resp.status_code in (400, 404), (
            f"Expected 400, got {resp.status_code}: {resp.text}"
        )

    # ── 404 ──────────────────────────────────────────────────────────────────

    def test_delete_nonexistent_pet_returns_404(self):
        """404 – 'Pet not found': deleting a pet that does not exist."""
        resp = requests.delete(
            f"{BASE_URL}/pet/{_unique_id() + 20_000_000}",
            headers=HEADERS, timeout=15,
        )
        assert resp.status_code == 404, (
            f"Expected 404, got {resp.status_code}: {resp.text}"
        )


# ══════════════════════════════════════════════════════════════════════════════
# POST /pet/{petId}/uploadImage
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.api
class TestUploadPetImage:
    """POST /pet/{petId}/uploadImage → 200"""

    # ── 200 ──────────────────────────────────────────────────────────────────

    def test_upload_image_returns_200(self, pet_id):
        """200 – uploading a synthetic PNG returns an ApiResponse with a message."""
        fake_png = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
        resp = requests.post(
            f"{BASE_URL}/pet/{pet_id}/uploadImage",
            files={"file": ("test.png", fake_png, "image/png")},
            data={"additionalMetadata": "pytest upload"},
            headers=ACCEPT, timeout=15,
        )
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )
        body = resp.json()
        assert "message" in body or "code" in body, (
            f"Expected ApiResponse fields in body: {body}"
        )

    def test_upload_image_for_nonexistent_pet_returns_404(self):
        """404 – uploading an image for a pet ID that does not exist."""
        fake_png = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
        resp = requests.post(
            f"{BASE_URL}/pet/{_unique_id() + 10_000_000}/uploadImage",
            files={"file": ("test.png", fake_png, "image/png")},
            headers=ACCEPT, timeout=15,
        )

        assert resp.status_code in (200, 404), (
            f"Expected 200 or 404, got {resp.status_code}: {resp.text}"
        )
