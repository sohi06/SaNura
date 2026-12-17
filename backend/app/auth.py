"""SaNura accounts: signup/login, session tokens, My Garden storage.

SQLite (stdlib only — no new dependencies). Passwords are hashed with
PBKDF2-HMAC-SHA256; session tokens are random and only their SHA-256
hash is stored, so a leaked DB does not leak usable tokens/passwords.

DB file: backend/sanura.db by default (git-ignored). Override with the
SANURA_DB_PATH environment variable (tests use a temp file).
"""

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROLES = {"farmer", "pharmacist"}  # farmer = chadkrishi (rooftop gardener)

DEMO_ACCOUNTS = [
    {"name": "Demo Chadkrishi", "email": "farmer@sanura.demo",
     "password": "farmer123", "role": "farmer"},
    {"name": "Demo Pharmacist", "email": "pharmacist@sanura.demo",
     "password": "pharma123", "role": "pharmacist"},
]

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PBKDF2_ITERATIONS = 200_000
_TOKEN_DAYS = 30


def db_path() -> Path:
    override = os.environ.get("SANURA_DB_PATH")
    if override:
        return Path(override)
    return Path(__file__).resolve().parent.parent / "sanura.db"


def _connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _now() -> datetime:
    return datetime.now(timezone.utc)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${_PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _algo, iterations, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"),
            bytes.fromhex(salt_hex), int(iterations),
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


def init_db() -> None:
    """Create tables if needed and seed the demo accounts (idempotent)."""
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('farmer', 'pharmacist')),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS garden_plants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                plant_name TEXT NOT NULL,
                crop_type TEXT NOT NULL DEFAULT 'Custom',
                planted_date TEXT,
                location TEXT,
                note TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        for demo in DEMO_ACCOUNTS:
            conn.execute(
                "INSERT OR IGNORE INTO users"
                " (name, email, password_hash, role, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (demo["name"], demo["email"], hash_password(demo["password"]),
                 demo["role"], _now().isoformat()),
            )


def _public_user(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "name": row["name"],
            "email": row["email"], "role": row["role"]}


class AuthError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def _validate_signup(name, email, password, role) -> tuple[str, str]:
    name = (name or "").strip()
    email = (email or "").strip().lower()
    if not name:
        raise AuthError(400, "Name is required.")
    if not _EMAIL_RE.match(email):
        raise AuthError(400, "Enter a valid email address.")
    if not password or len(password) < 6:
        raise AuthError(400, "Password must be at least 6 characters.")
    if role not in ROLES:
        raise AuthError(400, "Role must be 'farmer' (chadkrishi) or 'pharmacist'.")
    return name, email


def _issue_token(conn: sqlite3.Connection, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    expires = (_now() + timedelta(days=_TOKEN_DAYS)).isoformat()
    conn.execute(
        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (token_hash, user_id, expires),
    )
    return token


def signup(name, email, password, role) -> dict:
    init_db()
    name, email = _validate_signup(name, email, password, role)
    with _connect() as conn:
        exists = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()
        if exists:
            raise AuthError(409, "An account with this email already exists. Try logging in.")
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, role, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (name, email, hash_password(password), role, _now().isoformat()),
        )
        user_id = cur.lastrowid
        token = _issue_token(conn, user_id)
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return {"token": token, "user": _public_user(row)}


def login(email, password) -> dict:
    init_db()
    email = (email or "").strip().lower()
    if not email or not password:
        raise AuthError(400, "Email and password are required.")
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise AuthError(401, "Wrong email or password.")
        token = _issue_token(conn, row["id"])
    return {"token": token, "user": _public_user(row)}


def user_for_token(token: str | None) -> dict | None:
    if not token:
        return None
    init_db()
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with _connect() as conn:
        row = conn.execute(
            "SELECT u.*, s.expires_at AS session_expires FROM sessions s"
            " JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?",
            (token_hash,),
        ).fetchone()
        if row is None:
            return None
        if datetime.fromisoformat(row["session_expires"]) < _now():
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
            return None
    return _public_user(row)


def logout(token: str | None) -> None:
    if not token:
        return
    init_db()
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with _connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))


# ---------------------------------------------------------------- My Garden

def list_garden(user_id: int) -> list[dict]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM garden_plants WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def add_garden_plant(user_id: int, plant_name, crop_type,
                     planted_date, location, note) -> dict:
    init_db()
    plant_name = (plant_name or "").strip()
    if not plant_name:
        raise AuthError(400, "Plant name is required.")
    crop_type = (crop_type or "Custom").strip() or "Custom"
    planted_date = (planted_date or "").strip() or None
    if planted_date:
        try:
            datetime.strptime(planted_date, "%Y-%m-%d")
        except ValueError:
            raise AuthError(400, "Planted date must be YYYY-MM-DD.")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO garden_plants"
            " (user_id, plant_name, crop_type, planted_date, location, note, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, plant_name, crop_type, planted_date,
             (location or "").strip() or None,
             (note or "").strip() or None, _now().isoformat()),
        )
        row = conn.execute(
            "SELECT * FROM garden_plants WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return dict(row)


def delete_garden_plant(user_id: int, plant_id: int) -> bool:
    """Delete only if the plant belongs to this user (isolation)."""
    init_db()
    with _connect() as conn:
        cur = conn.execute(
            "DELETE FROM garden_plants WHERE id = ? AND user_id = ?",
            (plant_id, user_id),
        )
        return cur.rowcount > 0
