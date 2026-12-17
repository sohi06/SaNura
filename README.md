# SaNura — Plant Leaf Disease Detection

Full website with sign-in and **two portals**:

- **🌱 Chadkrishi portal** (rooftop gardener / farmer): scan a leaf ->
  disease, cause (karon), symptoms, remedy/treatment (protikaar,
  organic first), prevention (protirodh), confidence + top-3.
  Plus **My Garden**: keep your plants, tap a plant for its care card
  (watering, sunlight, soil, fertilizer, pruning, problems, harvest).
- **💊 Pharmacist portal**: scan a leaf -> plant identification with
  scientific name, family, origin, key compounds (with plant part),
  medicinal/traditional uses, medicines & products derived from the
  plant, and safety notes. Plus a searchable plant-profile library
  for all 14 crops (no scan needed).

Model: custom CNN trained on PlantVillage, 38 classes, 14 crops.
English/বাংলা UI toggle included.

**Demo accounts** (seeded automatically on first run, one-tap buttons
on the sign-in page too):

| Portal | Email | Password |
|---|---|---|
| Chadkrishi | `farmer@sanura.demo` | `farmer123` |
| Pharmacist | `pharmacist@sanura.demo` | `pharma123` |

Accounts and My Garden plants are stored in a local SQLite file
(`backend/sanura.db`, created on first run, git-ignored). Passwords
are PBKDF2-hashed. Login uses **JWT (HS256)** access tokens
(`Authorization: Bearer …`, payload: user id/email/role, expiry
`JWT_EXPIRE_DAYS`, default 7 days; logout discards the token
client-side). Secret comes from `JWT_SECRET` env — locally a dev
secret with a loud warning is used if unset, hosting-e obosshoi lomba
random `JWT_SECRET` set korte hobe.

**Email verification:** signing up sends a 6-digit code to the email
(15-minute expiry, max 5 attempts, resend with 60s cooldown) and the
account only activates after the code is entered — so a fake or
someone else's email cannot be used to open an account. Disposable
email domains (mailinator, tempmail, yopmail, …) are rejected, but
note: format/disposable checks alone prove nothing — **only entering
the code proves the user owns the email.** Demo accounts are
pre-verified. Locally, without SMTP configured, the code is printed
in the server CMD/console window (where `run.bat` is running) instead
of being emailed; set the `SMTP_*` variables (see
`backend/.env.example`) to send real email.

**One server serves everything:** the frontend lives inside the backend
(`backend/app/static/`) and FastAPI serves it, so opening
http://127.0.0.1:8000/ shows the SaNura app — no separate frontend
server, no API-URL setting.

## Folder structure

```
sanura/
├── README.md                  ← this file
└── backend/
    ├── run.bat                ← Windows: double-click to start
    ├── requirements.txt
    ├── Dockerfile
    ├── README.md              ← backend details + Hugging Face config
    ├── models/
    │   └── cnn_best.keras     ← PUT YOUR MODEL FILE HERE (not in the zip)
    ├── sanura.db              ← accounts + My Garden (auto-created, git-ignored)
    ├── tests/
    │   ├── test_predict.py
    │   └── test_auth_garden_profiles.py
    └── app/
        ├── main.py            ← FastAPI app: frontend + API routes
        ├── auth.py            ← signup/login, tokens, My Garden (SQLite)
        ├── model_loader.py    ← loads the Keras model once
        ├── preprocess.py      ← 224×224 RGB, 0–255 (do NOT divide by 255)
        ├── data/
        │   ├── class_names.json    ← 38 labels in training order
        │   ├── disease_info.json   ← cause/symptoms/treatment/prevention
        │   └── plant_profiles.json ← compounds/medicines/care, 14 crops
        └── static/            ← FRONTEND (served by FastAPI at /)
            ├── index.html
            ├── styles.css
            └── app.js
```

## Run it (Windows)

1. **Model file ta boshao.** Extract kora folder-e model file rakho:

   ```
   sanura\backend\models\cnn_best.keras
   ```

   (Zip-e model file nai — Kaggle theke download kora tomar
   `cnn_best.keras` copy kore boshao. Model chara app khulbe, kintu
   scan korle "Model not loaded" bolbe — iccha korei, jate fake
   result na ashe.)

2. **Start koro** — shohoj upay: `sanura\backend\run.bat` double-click.
   Ba cmd-te:

   ```bat
   cd sanura\backend
   venv\Scripts\activate
   uvicorn app.main:app --reload
   ```

   Prothombar venv na thakle:

   ```bat
   cd sanura\backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

3. **App kholo:** browser-e http://127.0.0.1:8000/
   Uporer dan dike **"Model ready"** pill dekhle bujhba model load
   hoyeche. Leaf-er chhobi upload/camera diye **Scan leaf** dao.

   API docs dekhte chaile: http://127.0.0.1:8000/docs

## Model load na hole

`backend\check-model.bat` double-click koro. Ota nijei bole dibe
problem kothay: file models\-e nai, nam `cnn_best.keras.zip` hoye
ache (rename-o kore dite parbe), zip-er bhitore extra folder ache,
ba shudhu `model.weights.h5` ache config chara. Server chalu thakle
`/health`-e `model_loaded` true kinao check kore.

## API (frontend eguloi use kore, same origin)

| Endpoint | What it does |
|---|---|
| `GET /` | SaNura frontend |
| `GET /health` | `{"status":"ok","model_loaded":true/false,"app":"SaNura"}` |
| `GET /classes` | All 38 classes with plant + condition |
| `GET /disease-info` | Full disease knowledge base (library UI) |
| `POST /auth/signup` | `{name,email,password,role}` -> unverified account + 6-digit code emailed (or printed to server console locally); response has `verification_required` + `delivery` (`email`/`console`), never the code |
| `POST /auth/verify` | `{email,code}` -> activates account, returns token |
| `POST /auth/resend` | `{email}` -> new code (60s cooldown) |
| `POST /auth/login` / `POST /auth/logout` / `GET /auth/me` | Session (Bearer token); unverified login -> 403 `email_not_verified` |
| `GET /plant-profiles` / `GET /plant-profiles/{plant}` | Compounds, medicines, care (14 crops) |
| `GET/POST /garden`, `DELETE /garden/{id}` | My Garden (login required, per-user) |
| `POST /predict` | Multipart form, field `file` (JPG/PNG/WebP, max 8 MB); response includes `plant_profile` |

## Important notes

- **Preprocessing:** notebook-e `Rescaling(1./255)` model-er bhitore ache,
  tai API 0-255 pixel pathay. Preprocessing-e abar 255 diye bhag korle
  prediction noshto hobe. (`backend/app/preprocess.py`-te boro kore lekha ache.)
- **Class order:** `backend/app/data/class_names.json` training-er
  LabelEncoder order-e sajano. Eta change koro na.
- **Low confidence:** confidence 0.60-er niche hole app "Not sure"
  warning dekhay — top-3 list dekhe miliye nio.
- PlantVillage chhobi lab-e tola (plain background), tai math-er
  (field) chhobite accuracy 97%-er cheye kom hobe — eta normal.

## GitHub-e update neya

Repo-te shudhu code thakbe (frontend + backend). `.gitignore` diye
model file (`cnn_best.keras`, 118 MB — GitHub-er 100 MB limit-er
upore), `venv/`, cache ar zip file baad deya ache, tai `git pull`
korle tomar local model file kokhono muche jabe na.

**Already clone kora thakle** (jemon `D:\SaNura`), notun version
ante shudhu:

```bat
cd /d D:\SaNura
git pull
cd backend
run.bat
```

Tarpor browser-e http://127.0.0.1:8000/ kholo — sign-in page ashbe,
demo button diye ba nijer account khule dhuko. `git pull` tomar
model file (`backend\models\cnn_best.keras` ba `.keras.zip`) ba
account database (`backend\sanura.db`) muchbe na — dutoi git-ignored.
Prothombar `run.bat` chalale venv banano / dependency install hote
koyek minute lagte pare; window bondho koro na.

**Fresh clone (notun computer-e):**

```bat
cd /d D:\
git clone https://github.com/sohi06/SaNura.git
copy "path\to\cnn_best.keras" "D:\SaNura\backend\models\cnn_best.keras"
cd /d D:\SaNura\backend
run.bat
```

Model file-ta ekbar-i `backend\models\`-e bosate hobe
(`cnn_best.keras.zip` nam-e thakleo cholbe — server nijei load kore);
erpor prottek update shudhu `git pull`.

## Hosting (deploy) — backend fully attached, hosting-ready

**Backend fully lagano ache:** ekta-i FastAPI server frontend + API +
auth (email verification shoho) + My Garden + model serve kore
(`backend/app/static/` theke frontend, same origin). Alada frontend
hosting lage na. `backend/Dockerfile` ready ache, `$PORT` honour kore.

### Hosting-e ja ja dite hobe (checklist)

1. **Model file** — `cnn_best.keras` (118 MB) GitHub-e nai (100 MB
   limit), tai hosting-e alada kore tulte hobe: Docker image-e
   `backend/models/cnn_best.keras` hishebe include koro, ba host-er
   file upload / Git LFS / GitHub Release theke ene boshao. Model na
   thakle site khulbe kintu scan-e 503 "Model not loaded" ashbe.
2. **Persistent disk for the database** — accounts + My Garden
   `sanura.db` (SQLite)-te thake. Host-e persistent volume/disk niye
   `SANURA_DB_PATH=/data/sanura.db` (path host onujayi) set koro;
   na hole prottek redeploy/restart-e account ar garden muche jabe.
3. **JWT_SECRET** — lomba random secret host-er env settings-e dao
   (`python -c "import secrets; print(secrets.token_urlsafe(48))"`).
   Na dile dev secret diye cholbe ar keu token forge korte parbe.
   Optionally `JWT_EXPIRE_DAYS` (default 7).
4. **SMTP credentials** — real verification email pathate
   `SMTP_HOST`, `SMTP_PORT` (default 587), `SMTP_USER`,
   `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_TLS` set koro
   (`backend/.env.example` dekho; Gmail hole App Password lagbe).
   SMTP na dile code server log/console-e print hobe — hosting-e
   real user seta dekhte pabe na, tai production-e SMTP must.
5. **HTTPS** — host-i dey (HF Spaces / Render / Railway shob-i free
   HTTPS dey); nijer domain lagale host-er settings theke jog koro.
6. **Secrets** — `.env` kokhono GitHub-e push koro na (`.gitignore`-e
   ache); host-er dashboard-e environment variable hishebe dao.

### Option 1: Hugging Face Spaces (free, shohoj)

1. huggingface.co-te Docker Space banao.
2. `backend/` folder-er vitore ja ache sob Space repo-te push koro
   (model file `models/cnn_best.keras` shoho; boro file-er jonno
   Git LFS lagte pare). `backend/README.md`-te Space config
   (`sdk: docker`, `app_port: 7860`) bosano ache, Dockerfile 7860
   port-e shone.
3. Space Settings → Variables and secrets-e `SMTP_*` dao.
   Note: free Space-er disk persistent na-o hote pare — account/
   garden dhore rakhte chaile persistent storage add koro ba
   `SANURA_DB_PATH` shei path-e dao.

### Option 2: Render / Railway

1. GitHub repo (`sohi06/SaNura`) connect kore **Docker** deploy
   choose koro, root directory / Dockerfile path `backend/` dao.
   `$PORT` host auto set kore, Dockerfile setai use kore.
2. Model file: image-e include koro (repo-te na thakay build-er age
   `backend/models/`-e rekhe private build, ba release/LFS theke
   download-er bebostha) — na hole scan cholbe na.
3. Persistent disk/volume add kore `SANURA_DB_PATH` shekhane dao
   (Render: Disk, Railway: Volume).
4. Environment variables-e `JWT_SECRET` ar `SMTP_*` dao
   (`.env.example` onujayi).
5. TensorFlow bhari — free tier-e slow/memory kom hote pare; pore
   ONNX/TFLite-e convert korle halka hobe.

Production-e CORS `allow_origins=["*"]` (local dev-er jonno) change
kore shudhu tomar domain dao (see `backend/app/main.py`).

## Tests

```bash
cd sanura/backend
pip install fastapi httpx pillow numpy python-multipart pytest
pytest -q   # stub model use kore, TensorFlow lage na
```

## Disclaimer

SaNura gives AI-based suggestions, not a professional diagnosis.
For severe or uncertain cases, consult a local agricultural extension
officer. Always follow pesticide label instructions and local regulations.

Compound and medicinal-use information in the pharmacist portal is for
research/education only and is not medical advice. Where no major
approved medicine is directly derived from a plant, the profile says
so and lists supplement/traditional uses instead. Consult a qualified
pharmacist or physician before using any plant preparation.
