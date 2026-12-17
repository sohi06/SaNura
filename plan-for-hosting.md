# SaNura — Plan for Hosting (fully hosting-ready)

Goal: SaNura-ke emon bhabe ready kora jate GitHub theke jekono host-e (Hugging Face Spaces / Render / Railway) deploy korlei chole, ar local PC-teo `git pull` + `run.bat` diye chole.

## Ekhon ja ache
- FastAPI backend ekai frontend + API + auth + My Garden + model scan serve kore (`backend/app/static/`, `/predict`, `/auth/*`, `/garden`, `/plant-profiles`)
- SQLite database (`backend/sanura.db`), PBKDF2 password hash, session token
- Model loader `cnn_best.keras` / `cnn_best.keras.zip` / `cnn_best.h5` shob nam-e load kore
- Dockerfile ache, `$PORT` honour kore (HF Spaces 7860)
- GitHub repo: https://github.com/sohi06/SaNura — model (118 MB) ar venv `.gitignore`-e baad

## Ki ki korte hobe (ei order-e)

### 1. JWT authentication
- Session token-er bodle JWT (HS256) access token: login-e issue, `Authorization: Bearer <token>` diye verify
- Secret env var `JWT_SECRET` theke; local-e na thakle dev secret + warning, hosting-e obosshoi set korte hobe
- Token expiry (default 7 din, `JWT_EXPIRE_DAYS`), payload-e user id, email, role, exp
- Tamper/expired token reject; logout client-side token fele dey
- Demo account ager motoi kaj korbe

### 2. Email verification (bhuya email cholbe na)
- Signup → unverified account + 6-digit code (hashed, 15 min expiry, attempt limit)
- Code email-e jabe SMTP diye (`SMTP_HOST/PORT/USER/PASSWORD/FROM` env var)
- SMTP na thakle (local test) code server-er CMD/console-e dekhabe, API response-e code jabe na
- Verify na korle login hobe na (403 `email_not_verified`); resend endpoint (60s cooldown)
- Disposable email domain (mailinator, tempmail ityadi) signup-ei reject
- Purono account migration-e verified dhora hobe, demo account verified

### 3. Hosting config
- `backend/.env.example`: `JWT_SECRET`, `JWT_EXPIRE_DAYS`, `SMTP_*`, `PORT`, `SANURA_DB_PATH`, `SANURA_MODEL_PATH` (optional)
- Database path env diye bodlano jabe, jate host-er persistent disk-e rakha jay
- `.env` `.gitignore`-e (secret kokhono GitHub-e jabe na)
- Dockerfile check: app copy, port, model folder jayga ready
- README-te hosting step: HF Spaces / Render / Railway, env var list, model upload

### 4. Ja hosting-er somoy user-ke dite hobe (code diye hobe na)
- Model file `cnn_best.keras` (118 MB, GitHub-e nai) — host-e upload / Git LFS / Release theke download
- `JWT_SECRET` — lomba random secret, host-er env settings-e
- SMTP credential — asol email-e verification code pathate (Gmail app password / Brevo / Resend ityadi)
- Persistent storage — database jate restart-e na muche (na hole account/garden reset hobe)
- HTTPS host nijei dey (HF/Render/Railway shobai)

### 5. Test + push
- Test: JWT issue/verify/tamper/expire, signup → unverified login block → wrong code → correct code → login, disposable email reject, demo login, garden isolation
- Full pytest + `node --check app.js`
- GitHub-e push, user `git pull` + Ctrl+F5 kore nibe; model ar database muchbe na

## Pore chaile (ekhon na)
- Password reset email diye
- PostgreSQL (boro user base hole SQLite theke migrate)
- Rate limiting / captcha signup-e
- Custom domain

## Status (2026-12-17)
- [x] 1. JWT authentication (HS256 stdlib, `JWT_SECRET`, `JWT_EXPIRE_DAYS` default 7, tamper/expire reject, demo login ok)
- [x] 2. Email verification (6-digit code, SMTP/console, disposable reject, migration-e purono user verified)
- [x] 3. Hosting config (`backend/.env.example`, `SANURA_DB_PATH`, `SANURA_MODEL_PATH`, `.env` gitignored, Dockerfile + README hosting step)
- [ ] 4. Hosting-er somoy user-ke dite hobe: model file, `JWT_SECRET`, SMTP credential, persistent storage
- [x] 5. Test (JWT + verification + garden isolation; full pytest + node --check) — GitHub push parent korbe
