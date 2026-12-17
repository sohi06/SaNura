"""SaNura accounts: signup/login, email verification, My Garden.

SQLite (stdlib only — no new dependencies). Passwords are hashed with
PBKDF2-HMAC-SHA256. Auth uses JWT (HS256, stdlib hmac) access tokens:
secret from JWT_SECRET env (dev fallback + loud warning if unset —
hosting MUST set a long random JWT_SECRET), expiry JWT_EXPIRE_DAYS
(default 7). Payload: sub (user id), email, role, iat, exp. Logout is
client-side (frontend discards the token).

Email verification: signup creates an UNVERIFIED account and a 6-digit
code (only its hash is stored, 15-minute expiry, max 5 attempts). The
code is emailed via SMTP when SMTP_HOST etc. are configured (see
backend/.env.example); without SMTP (local dev) it is printed to the
server console instead — the code is never returned by the API.
Login is blocked until the code is entered, so an account cannot be
activated with an email the user does not own. Demo accounts and
accounts that existed before verification was added are verified.

DB file: backend/sanura.db by default (git-ignored). Override with the
SANURA_DB_PATH environment variable (tests use a temp file; hosting
should point it at a persistent disk).
"""

import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import smtplib
import sqlite3
from email.message import EmailMessage
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROLES = {"farmer", "pharmacist"}  # farmer = chadkrishi (rooftop gardener)

DEMO_ACCOUNTS = [
    {"name": "Demo Chadkrishi", "email": "farmer@sanura.demo",
     "password": "farmer123", "role": "farmer"},
    {"name": "Demo Pharmacist", "email": "pharmacist@sanura.demo",
     "password": "pharma123", "role": "pharmacist"},
]

_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
# Obvious throwaway inboxes. This is only a speed bump — the 6-digit
# verification code is what actually proves the user owns the email.
DISPOSABLE_DOMAINS = {
    "mailinator.com", "tempmail.com", "guerrillamail.com",
    "10minutemail.com", "yopmail.com", "throwawaymail.com",
}
_PBKDF2_ITERATIONS = 200_000
_TOKEN_DAYS = 30  # legacy session table only; JWT uses JWT_EXPIRE_DAYS
_CODE_TTL = timedelta(minutes=15)
_CODE_MAX_ATTEMPTS = 5
_RESEND_COOLDOWN = timedelta(seconds=60)

logger = logging.getLogger("sanura.auth")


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
                created_at TEXT NOT NULL,
                email_verified INTEGER NOT NULL DEFAULT 1,
                verification_code_hash TEXT,
                verification_expires_at TEXT,
                verification_attempts INTEGER NOT NULL DEFAULT 0,
                verification_sent_at TEXT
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
        # Migration for DBs created before email verification existed.
        # DEFAULT 1 = accounts that already existed stay verified and
        # are never locked out; only NEW signups start unverified.
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(users)")}
        for column, ddl in [
            ("email_verified", "INTEGER NOT NULL DEFAULT 1"),
            ("verification_code_hash", "TEXT"),
            ("verification_expires_at", "TEXT"),
            ("verification_attempts", "INTEGER NOT NULL DEFAULT 0"),
            ("verification_sent_at", "TEXT"),
        ]:
            if column not in existing:
                conn.execute(f"ALTER TABLE users ADD COLUMN {column} {ddl}")
        for demo in DEMO_ACCOUNTS:
            conn.execute(
                "INSERT OR IGNORE INTO users"
                " (name, email, password_hash, role, created_at, email_verified)"
                " VALUES (?, ?, ?, ?, ?, 1)",
                (demo["name"], demo["email"], hash_password(demo["password"]),
                 demo["role"], _now().isoformat()),
            )
            conn.execute(
                "UPDATE users SET email_verified = 1 WHERE email = ?",
                (demo["email"],),
            )


def _public_user(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "name": row["name"],
            "email": row["email"], "role": row["role"]}


class AuthError(Exception):
    def __init__(self, status: int, detail: str, code: str | None = None):
        super().__init__(detail)
        self.status = status
        self.detail = detail
        self.code = code  # machine-readable, e.g. "email_not_verified"


def email_verification_required() -> bool:
    """Email verification is OFF for now (user decision 2026-12-17).
    Set EMAIL_VERIFICATION_REQUIRED=true in the environment (with SMTP
    configured) to turn the 6-digit code flow back on."""
    return os.environ.get("EMAIL_VERIFICATION_REQUIRED", "").strip().lower() in ("1", "true", "yes")


def _validate_signup(name, email, password, role) -> tuple[str, str]:
    name = (name or "").strip()
    email = (email or "").strip().lower()
    if not name:
        raise AuthError(400, "Name is required.")
    if not _EMAIL_RE.match(email):
        raise AuthError(400, "Enter a valid email address "
                             "(a phone number or fake email will not work).")
    if email.rsplit("@", 1)[-1] in DISPOSABLE_DOMAINS:
        raise AuthError(400, "Disposable/temporary email addresses are not "
                             "allowed. Use a real email you own — a "
                             "verification code will be sent to it.")
    if not password or len(password) < 6:
        raise AuthError(400, "Password must be at least 6 characters.")
    if role not in ROLES:
        raise AuthError(400, "Role must be 'farmer' (chadkrishi) or 'pharmacist'.")
    return name, email


# ------------------------------------------------------------------- JWT
# HS256 implemented with stdlib only (hmac/hashlib/base64) — no PyJWT.
_DEV_JWT_SECRET = "sanura-dev-secret-change-me-in-production"
_jwt_warned = False


def _jwt_secret() -> bytes:
    global _jwt_warned
    secret = os.environ.get("JWT_SECRET", "").strip()
    if secret:
        return secret.encode("utf-8")
    if not _jwt_warned:
        _jwt_warned = True
        print("=" * 60, flush=True)
        print("WARNING: JWT_SECRET is not set — using a DEV secret. "
              "Anyone can forge tokens. Set JWT_SECRET (long random "
              "string) in the environment before hosting!", flush=True)
        print("=" * 60, flush=True)
        logger.warning("JWT_SECRET not set; using dev secret")
    return _DEV_JWT_SECRET.encode("utf-8")


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def create_jwt(user: dict, expires_delta: timedelta | None = None) -> str:
    """HS256 JWT for a user row/dict with id, email, role."""
    now = _now()
    if expires_delta is None:
        try:
            days = float(os.environ.get("JWT_EXPIRE_DAYS", "7") or "7")
        except ValueError:
            days = 7.0
        expires_delta = timedelta(days=days)
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": str(user["id"]),
        "email": user["email"],
        "role": user["role"],
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }
    signing = ".".join([
        _b64url(json.dumps(header, separators=(",", ":")).encode()),
        _b64url(json.dumps(payload, separators=(",", ":")).encode()),
    ])
    signature = hmac.new(_jwt_secret(), signing.encode("ascii"),
                         hashlib.sha256).digest()
    return f"{signing}.{_b64url(signature)}"


def decode_jwt(token: str) -> dict | None:
    """Verify signature + expiry; return payload or None if invalid."""
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(_b64url_decode(header_b64))
        if header.get("alg") != "HS256":
            return None
        signing = f"{header_b64}.{payload_b64}"
        expected = hmac.new(_jwt_secret(), signing.encode("ascii"),
                            hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _b64url_decode(signature_b64)):
            return None
        payload = json.loads(_b64url_decode(payload_b64))
        if int(payload.get("exp", 0)) <= int(_now().timestamp()):
            return None
        return payload
    except Exception:
        return None


def _issue_token(row) -> str:
    """JWT access token for a verified user row."""
    return create_jwt({"id": row["id"], "email": row["email"],
                       "role": row["role"]})



# ------------------------------------------------------- email verification

def _code_hash(email: str, code: str) -> str:
    return hashlib.sha256(f"{email}:{code}".encode("utf-8")).hexdigest()


def _smtp_configured() -> bool:
    return bool(os.environ.get("SMTP_HOST", "").strip())


def deliver_verification_code(email: str, code: str) -> str:
    """Send the code by SMTP, or print it to the server console.

    Returns the delivery channel: "email" or "console". The code itself
    is never returned to API callers.
    """
    if not _smtp_configured():
        # Local dev without SMTP: the person running the server (same
        # person signing up on their own PC) reads it from the CMD window.
        print("=" * 60, flush=True)
        print(f"SaNura verification code for {email}: {code}", flush=True)
        print("(No SMTP configured — code printed here for local dev. "
              "It expires in 15 minutes.)", flush=True)
        print("=" * 60, flush=True)
        logger.info("Verification code for %s printed to console", email)
        return "console"

    host = os.environ["SMTP_HOST"].strip()
    port = int(os.environ.get("SMTP_PORT", "587") or "587")
    user = os.environ.get("SMTP_USER", "").strip()
    password = os.environ.get("SMTP_PASSWORD", "")
    sender = os.environ.get("SMTP_FROM", "").strip() or user
    use_tls = os.environ.get("SMTP_TLS", "true").strip().lower() \
        not in ("0", "false", "no", "off")

    msg = EmailMessage()
    msg["Subject"] = "SaNura verification code"
    msg["From"] = sender
    msg["To"] = email
    msg.set_content(
        f"Your SaNura verification code is: {code}\n\n"
        "It expires in 15 minutes. If you did not create a SaNura "
        "account, you can ignore this email.\n"
    )
    try:
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=20)
        else:
            server = smtplib.SMTP(host, port, timeout=20)
            if use_tls:
                server.starttls()
        with server:
            if user:
                server.login(user, password)
            server.send_message(msg)
    except Exception as exc:  # SMTP down / wrong credentials, etc.
        logger.exception("Could not send verification email to %s", email)
        raise AuthError(
            502, "Could not send the verification email. Check the "
                 "server SMTP settings, then use Resend code.") from exc
    return "email"


def _new_code(conn: sqlite3.Connection, user_id: int, email: str) -> str:
    """Generate + store (hashed) a fresh code; returns delivery channel."""
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = _now()
    conn.execute(
        "UPDATE users SET verification_code_hash = ?,"
        " verification_expires_at = ?, verification_attempts = 0,"
        " verification_sent_at = ? WHERE id = ?",
        (_code_hash(email, code), (now + _CODE_TTL).isoformat(),
         now.isoformat(), user_id),
    )
    conn.commit()  # code must survive even if sending fails (resend works)
    return deliver_verification_code(email, code)


def verify_email(email, code) -> dict:
    """Activate an account with its 6-digit code; logs the user in."""
    init_db()
    email = (email or "").strip().lower()
    code = (code or "").strip()
    if not email or not code:
        raise AuthError(400, "Email and verification code are required.")
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is None:
            raise AuthError(400, "Invalid verification code.",
                            code="invalid_code")
        if row["email_verified"]:
            token = _issue_token(row)
            return {"token": token, "user": _public_user(row),
                    "status": "already_verified"}
        if not row["verification_code_hash"] or \
                row["verification_attempts"] >= _CODE_MAX_ATTEMPTS:
            raise AuthError(400, "This code is no longer valid. "
                                 "Use Resend code to get a new one.",
                            code="code_invalidated")
        if row["verification_expires_at"] and \
                datetime.fromisoformat(row["verification_expires_at"]) < _now():
            raise AuthError(400, "This code has expired. "
                                 "Use Resend code to get a new one.",
                            code="code_expired")
        if not hmac.compare_digest(_code_hash(email, code),
                                   row["verification_code_hash"]):
            attempts = row["verification_attempts"] + 1
            conn.execute(
                "UPDATE users SET verification_attempts = ? WHERE id = ?",
                (attempts, row["id"]))
            conn.commit()  # persist attempt count before raising
            left = _CODE_MAX_ATTEMPTS - attempts
            raise AuthError(
                400, "Wrong verification code." +
                (f" {left} attempt(s) left." if left > 0 else
                 " Use Resend code to get a new one."),
                code="invalid_code")
        conn.execute(
            "UPDATE users SET email_verified = 1,"
            " verification_code_hash = NULL, verification_expires_at = NULL,"
            " verification_attempts = 0 WHERE id = ?", (row["id"],))
        token = _issue_token(row)
        row = conn.execute("SELECT * FROM users WHERE id = ?",
                           (row["id"],)).fetchone()
    return {"token": token, "user": _public_user(row), "status": "verified"}


def resend_verification(email) -> dict:
    """Regenerate + resend the code (60s cooldown between sends)."""
    init_db()
    email = (email or "").strip().lower()
    if not email:
        raise AuthError(400, "Email is required.")
    delivery = "email" if _smtp_configured() else "console"
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        # Unknown / already-verified emails get the same generic answer
        # (no account enumeration); nothing is sent for them.
        if row is None or row["email_verified"]:
            return {"verification_required": True, "delivery": delivery,
                    "email": email}
        if row["verification_sent_at"]:
            sent = datetime.fromisoformat(row["verification_sent_at"])
            wait = _RESEND_COOLDOWN - (_now() - sent)
            if wait.total_seconds() > 0:
                raise AuthError(
                    429, f"Please wait {int(wait.total_seconds()) + 1}s "
                         "before asking for another code.",
                    code="resend_cooldown")
        delivery = _new_code(conn, row["id"], email)
    return {"verification_required": True, "delivery": delivery,
            "email": email}


def signup(name, email, password, role) -> dict:
    """Create an UNVERIFIED account and send a verification code.

    No session token is issued here — login only works after
    POST /auth/verify with the code sent to the email (or printed to
    the server console in local dev without SMTP).
    """
    init_db()
    name, email = _validate_signup(name, email, password, role)
    with _connect() as conn:
        exists = conn.execute(
            "SELECT id, email_verified FROM users WHERE email = ?", (email,)
        ).fetchone()
        if exists:
            if email_verification_required() and not exists["email_verified"]:
                raise AuthError(
                    409, "This email is already registered but not "
                         "verified yet. Enter the verification code, "
                         "or use Resend code.",
                    code="email_not_verified")
            raise AuthError(409, "An account with this email already exists. Try logging in.")
        required = email_verification_required()
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, role, created_at,"
            " email_verified) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, hash_password(password), role, _now().isoformat(),
             0 if required else 1),
        )
        user_id = cur.lastrowid
        conn.commit()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not required:
            return {"verification_required": False,
                    "token": _issue_token(row), "user": _public_user(row)}
        delivery = _new_code(conn, user_id, email)
    return {"verification_required": True, "delivery": delivery,
            "email": email, "user": _public_user(row)}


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
        if email_verification_required() and not row["email_verified"]:
            raise AuthError(
                403, "Your email is not verified yet. Enter the 6-digit "
                     "code sent to your email (or use Resend code).",
                code="email_not_verified")
        if not row["email_verified"]:
            # Verification off: activate accounts created while it was on.
            conn.execute("UPDATE users SET email_verified = 1 WHERE id = ?",
                         (row["id"],))
            conn.commit()
        token = _issue_token(row)
    return {"token": token, "user": _public_user(row)}


def user_for_token(token: str | None) -> dict | None:
    """Resolve a JWT Bearer token to its (verified) user, else None.
    Tampered or expired tokens are rejected."""
    if not token:
        return None
    payload = decode_jwt(token)
    if payload is None:
        return None
    init_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE id = ?", (payload.get("sub"),)
        ).fetchone()
        if row is None:
            return None
        if email_verification_required() and not row["email_verified"]:
            return None
        if row["email"] != payload.get("email"):
            return None
    return _public_user(row)


def logout(token: str | None) -> None:
    """JWT logout is client-side (frontend discards the token).
    Endpoint kept harmless for compatibility; nothing to revoke
    server-side without a denylist."""
    return None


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
