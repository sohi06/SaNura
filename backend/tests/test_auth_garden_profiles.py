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


CODES = {}  # email -> last verification code (captured, not emailed)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("SANURA_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("EMAIL_VERIFICATION_REQUIRED", "true")
    for var in ["SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM"]:
        monkeypatch.delenv(var, raising=False)
    CODES.clear()

    def fake_deliver(email, code):
        CODES[email] = code
        return "console"

    monkeypatch.setattr(auth, "deliver_verification_code", fake_deliver)
    auth.init_db()
    yield


def signup(email="a@example.com", role="farmer", password="secret1", name="Ayesha"):
    return client.post("/auth/signup", json={
        "name": name, "email": email, "password": password, "role": role})


def signup_verified(email="a@example.com", role="farmer",
                    password="secret1", name="Ayesha"):
    """Signup + verify with the captured code; returns session token."""
    r = signup(email=email, role=role, password=password, name=name)
    assert r.status_code == 201, r.text
    assert r.json()["verification_required"] is True
    r = client.post("/auth/verify",
                    json={"email": email, "code": CODES[email]})
    assert r.status_code == 200, r.text
    return r.json()["token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ------------------------------------------------------------------- auth

def test_signup_login_me_logout_flow():
    r = signup(role="pharmacist")
    assert r.status_code == 201
    body = r.json()
    assert body["verification_required"] is True
    assert body["delivery"] == "console"  # no SMTP in tests
    assert "token" not in body            # no session before verifying
    assert CODES["a@example.com"] not in r.text  # code never in API
    token = signup_verified(email="p@example.com", role="pharmacist")

    r = client.get("/auth/me", headers=auth_header(token))
    assert r.status_code == 200
    assert r.json()["name"] == "Ayesha"

    r = client.post("/auth/login",
                    json={"email": "p@example.com", "password": "secret1"})
    assert r.status_code == 200
    assert r.json()["user"]["role"] == "pharmacist"

    # JWT logout is client-side (frontend discards the token);
    # the endpoint stays harmless and the token itself expires by exp.
    r = client.post("/auth/logout", headers=auth_header(token))
    assert r.status_code == 200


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
    token_a = signup_verified(email="a@example.com")
    token_b = signup_verified(email="b@example.com", name="Babul")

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
    token = signup_verified()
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


# ----------------------------------------------------- email verification

def test_unverified_login_blocked_until_code_entered():
    r = signup(email="new@example.com")
    assert r.status_code == 201
    # Login blocked with machine-readable code
    r = client.post("/auth/login",
                    json={"email": "new@example.com", "password": "secret1"})
    assert r.status_code == 403
    assert r.json()["code"] == "email_not_verified"
    # Wrong code rejected
    wrong = "000000" if CODES["new@example.com"] != "000000" else "111111"
    r = client.post("/auth/verify",
                    json={"email": "new@example.com", "code": wrong})
    assert r.status_code == 400
    # Correct code activates + logs in
    r = client.post("/auth/verify", json={
        "email": "new@example.com", "code": CODES["new@example.com"]})
    assert r.status_code == 200
    assert r.json()["token"]
    # Now normal login works
    r = client.post("/auth/login",
                    json={"email": "new@example.com", "password": "secret1"})
    assert r.status_code == 200


def test_disposable_and_fake_emails_rejected():
    for email in ["x@mailinator.com", "x@tempmail.com", "x@yopmail.com",
                  "01925241718", "not-an-email", "a@b"]:
        r = signup(email=email)
        assert r.status_code == 400, email


def test_resend_cooldown_and_new_code():
    signup(email="r@example.com")
    first = CODES["r@example.com"]
    # Immediate resend -> 60s cooldown
    r = client.post("/auth/resend", json={"email": "r@example.com"})
    assert r.status_code == 429
    assert r.json()["code"] == "resend_cooldown"
    # After cooldown (simulate by backdating sent_at) a new code comes
    import sqlite3
    conn = sqlite3.connect(auth.db_path())
    conn.execute("UPDATE users SET verification_sent_at = "
                 "'2020-01-01T00:00:00+00:00' WHERE email = 'r@example.com'")
    conn.commit(); conn.close()
    r = client.post("/auth/resend", json={"email": "r@example.com"})
    assert r.status_code == 200
    assert r.json()["delivery"] == "console"
    assert "r@example.com" in CODES
    # New code verifies (old code may coincidentally match; use new)
    r = client.post("/auth/verify", json={
        "email": "r@example.com", "code": CODES["r@example.com"]})
    assert r.status_code == 200
    assert first  # captured earlier


def test_code_attempts_limited():
    signup(email="try@example.com")
    wrong = "000000" if CODES["try@example.com"] != "000000" else "111111"
    for _ in range(5):
        r = client.post("/auth/verify",
                        json={"email": "try@example.com", "code": wrong})
        assert r.status_code == 400
    # Even the correct code no longer works after 5 wrong attempts
    r = client.post("/auth/verify", json={
        "email": "try@example.com", "code": CODES["try@example.com"]})
    assert r.status_code == 400


def test_console_delivery_prints_code(capsys, monkeypatch):
    # Restore the real delivery function: no SMTP -> console print
    monkeypatch.undo()
    import os
    os.environ["SANURA_DB_PATH"] = str(auth.db_path())
    delivery = auth.deliver_verification_code("dev@example.com", "424242")
    assert delivery == "console"
    assert "424242" in capsys.readouterr().out


def test_existing_users_stay_verified_after_migration(tmp_path, monkeypatch):
    # DB from before verification existed (no verification columns)
    import sqlite3
    db = tmp_path / "old.db"
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                 " name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,"
                 " password_hash TEXT NOT NULL, role TEXT NOT NULL,"
                 " created_at TEXT NOT NULL)")
    conn.execute("INSERT INTO users (name,email,password_hash,role,created_at)"
                 " VALUES ('Old','old@example.com',?,'farmer','2026-01-01')",
                 (auth.hash_password("secret1"),))
    conn.commit(); conn.close()
    monkeypatch.setenv("SANURA_DB_PATH", str(db))
    auth.init_db()  # migration adds columns, existing user verified=1
    r = client.post("/auth/login",
                    json={"email": "old@example.com", "password": "secret1"})
    assert r.status_code == 200


# --------------------------------------------------------------------- JWT

def test_jwt_valid_token_works_on_me_and_garden():
    token = signup_verified(email="jwt@example.com", role="pharmacist")
    assert token.count(".") == 2  # header.payload.signature
    r = client.get("/auth/me", headers=auth_header(token))
    assert r.status_code == 200
    assert r.json()["email"] == "jwt@example.com"
    assert r.json()["role"] == "pharmacist"
    r = client.post("/garden", headers=auth_header(token),
                    json={"plant_name": "JWT tomato", "crop_type": "Tomato"})
    assert r.status_code == 201
    r = client.get("/garden", headers=auth_header(token))
    assert [p["plant_name"] for p in r.json()] == ["JWT tomato"]


def test_jwt_tampered_token_rejected():
    token = signup_verified(email="tamper@example.com")
    header, payload, signature = token.split(".")
    # Tamper payload (role escalation attempt) without re-signing
    import base64, json
    data = json.loads(base64.urlsafe_b64decode(payload + "=="))
    data["role"] = "pharmacist"
    forged_payload = base64.urlsafe_b64encode(
        json.dumps(data).encode()).rstrip(b"=").decode()
    forged = f"{header}.{forged_payload}.{signature}"
    assert client.get("/auth/me", headers=auth_header(forged)).status_code == 401
    # Tamper signature
    bad_sig = f"{header}.{payload}." + ("A" * len(signature))
    assert client.get("/auth/me", headers=auth_header(bad_sig)).status_code == 401
    assert client.get("/garden", headers=auth_header(forged)).status_code == 401


def test_jwt_expired_token_rejected():
    from datetime import timedelta
    signup_verified(email="exp@example.com")
    # Craft an already-expired JWT for the same user
    import sqlite3
    conn = sqlite3.connect(auth.db_path()); conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM users WHERE email='exp@example.com'").fetchone()
    conn.close()
    expired = auth.create_jwt(
        {"id": row["id"], "email": row["email"], "role": row["role"]},
        expires_delta=timedelta(days=-1))
    assert client.get("/auth/me", headers=auth_header(expired)).status_code == 401
    assert client.get("/garden", headers=auth_header(expired)).status_code == 401


def test_signup_without_email_verification_by_default(monkeypatch):
    # User decision 2026-12-17: verification off for now.
    monkeypatch.delenv("EMAIL_VERIFICATION_REQUIRED", raising=False)
    r = signup(email="direct@example.com")
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["verification_required"] is False
    assert body["token"]
    r = client.post("/auth/login", json={
        "email": "direct@example.com", "password": "secret1"})
    assert r.status_code == 200, r.text
