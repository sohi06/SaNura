"""Tests for SaNura accounts, My Garden and plant profiles.

Run from backend/:  pytest -q
Each test gets a fresh temp SQLite DB via SANURA_DB_PATH.
"""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # backend/

from app import auth  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("SANURA_DB_PATH", str(tmp_path / "test.db"))
    auth.init_db()
    yield


def signup(email="a@example.com", role="farmer", password="secret1", name="Ayesha"):
    return client.post("/auth/signup", json={
        "name": name, "email": email, "password": password, "role": role})


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ------------------------------------------------------------------- auth

def test_signup_login_me_logout_flow():
    r = signup(role="pharmacist")
    assert r.status_code == 201
    body = r.json()
    assert body["user"]["role"] == "pharmacist"
    assert body["user"]["email"] == "a@example.com"
    token = body["token"]

    r = client.get("/auth/me", headers=auth_header(token))
    assert r.status_code == 200
    assert r.json()["name"] == "Ayesha"

    r = client.post("/auth/login",
                    json={"email": "a@example.com", "password": "secret1"})
    assert r.status_code == 200
    assert r.json()["user"]["role"] == "pharmacist"

    r = client.post("/auth/logout", headers=auth_header(token))
    assert r.status_code == 200
    r = client.get("/auth/me", headers=auth_header(token))
    assert r.status_code == 401


def test_signup_duplicate_email_409_and_validation():
    assert signup().status_code == 201
    assert signup().status_code == 409
    assert signup(email="not-an-email").status_code == 400
    assert signup(email="b@example.com", password="123").status_code == 400
    assert signup(email="c@example.com", role="admin").status_code == 400


def test_login_wrong_password_401():
    signup()
    r = client.post("/auth/login",
                    json={"email": "a@example.com", "password": "wrong-pass"})
    assert r.status_code == 401
    r = client.post("/auth/login",
                    json={"email": "nobody@example.com", "password": "secret1"})
    assert r.status_code == 401


def test_demo_accounts_seeded():
    for email, password, role in [
            ("farmer@sanura.demo", "farmer123", "farmer"),
            ("pharmacist@sanura.demo", "pharma123", "pharmacist")]:
        r = client.post("/auth/login",
                        json={"email": email, "password": password})
        assert r.status_code == 200, email
        assert r.json()["user"]["role"] == role


def test_me_requires_login():
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers=auth_header("bogus")).status_code == 401


# --------------------------------------------------------------- My Garden

def test_garden_crud_and_user_isolation():
    token_a = signup(email="a@example.com").json()["token"]
    token_b = signup(email="b@example.com", name="Babul").json()["token"]

    # No login -> 401
    assert client.get("/garden").status_code == 401
    assert client.post("/garden", json={"plant_name": "X"}).status_code == 401

    r = client.post("/garden", headers=auth_header(token_a), json={
        "plant_name": "My tomato 1", "crop_type": "Tomato",
        "planted_date": "2026-12-01", "location": "rooftop", "note": "sunny corner"})
    assert r.status_code == 201
    plant = r.json()
    assert plant["plant_name"] == "My tomato 1"
    assert plant["crop_type"] == "Tomato"

    # Owner sees it, other user does not
    mine = client.get("/garden", headers=auth_header(token_a)).json()
    assert [p["id"] for p in mine] == [plant["id"]]
    assert client.get("/garden", headers=auth_header(token_b)).json() == []

    # Other user cannot delete it
    r = client.delete(f"/garden/{plant['id']}", headers=auth_header(token_b))
    assert r.status_code == 404
    assert len(client.get("/garden", headers=auth_header(token_a)).json()) == 1

    # Owner deletes it
    r = client.delete(f"/garden/{plant['id']}", headers=auth_header(token_a))
    assert r.status_code == 200
    assert client.get("/garden", headers=auth_header(token_a)).json() == []


def test_garden_validation():
    token = signup().json()["token"]
    r = client.post("/garden", headers=auth_header(token),
                    json={"plant_name": "  "})
    assert r.status_code == 400
    r = client.post("/garden", headers=auth_header(token), json={
        "plant_name": "Mint", "planted_date": "01/12/2026"})
    assert r.status_code == 400
    # Custom plant with defaults works
    r = client.post("/garden", headers=auth_header(token),
                    json={"plant_name": "Mint"})
    assert r.status_code == 201
    assert r.json()["crop_type"] == "Custom"


# ----------------------------------------------------------- plant profiles

EXPECTED_CROPS = {"Apple", "Blueberry", "Cherry (including sour)", "Corn (maize)",
                  "Grape", "Orange", "Peach", "Pepper, bell", "Potato",
                  "Raspberry", "Soybean", "Squash", "Strawberry", "Tomato"}


def test_plant_profiles_all_14_with_required_fields():
    r = client.get("/plant-profiles")
    assert r.status_code == 200
    body = r.json()
    assert body["disclaimer"]
    profiles = body["profiles"]
    assert {p["plant"] for p in profiles} == EXPECTED_CROPS
    for p in profiles:
        assert p["scientific_name"] and p["family"] and p["origin"]
        assert len(p["compounds"]) >= 3
        for c in p["compounds"]:
            assert c["name"] and c["part"] and c["note"]
        assert p["medicinal_uses"] and p["medicines_products"]
        assert p["safety_notes"]
        care = p["care"]
        for key in ["watering", "sunlight", "soil", "fertilizer",
                    "pruning", "common_problems", "harvest"]:
            assert care[key], (p["plant"], key)


def test_plant_profile_single_and_alias_and_404():
    r = client.get("/plant-profiles/Tomato")
    assert r.status_code == 200
    assert r.json()["scientific_name"] == "Solanum lycopersicum"
    assert any("Lycopene" in c["name"] for c in r.json()["compounds"])

    r = client.get("/plant-profiles/bell pepper")
    assert r.status_code == 200
    assert r.json()["plant"] == "Pepper, bell"

    assert client.get("/plant-profiles/Dragonfruit").status_code == 404


def test_frontend_has_portals_and_garden():
    html = client.get("/").text
    assert "SaNura" in html
    js = client.get("/static/app.js").text
    for needle in ["/auth/login", "/auth/signup", "/garden",
                   "/plant-profiles", "/predict", "pharmacist", "farmer"]:
        assert needle in js, needle
