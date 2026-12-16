---
title: SaNura Backend
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# SaNura (FastAPI backend + built-in frontend)

Plant leaf disease detection app + API: 38 PlantVillage classes, top-3
predictions, low-confidence warning, and a disease knowledge base
(cause / symptoms / organic + chemical treatment / prevention).

## 1. Add the model (sobcheye important step)

Put your trained checkpoint exactly here:

```
backend/models/cnn_best.keras
```

On Kaggle it was saved at
`/kaggle/working/Leaf_Disease_Detection/models/cnn_best.keras` —
download that file and copy it into `backend/models/`.
(Model file na dile `/predict` 503 error dibe — fake prediction dibe na.)

## 2. Install and run locally

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt # includes TensorFlow (bড় download)
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/ — SaNura frontend (in `app/static/`) is
served by this same server, no separate frontend needed.
API docs: http://127.0.0.1:8000/docs

Windows-e shohoj upay: `run.bat` double-click koro.

Folder tree:

```
backend/
├── run.bat               Windows launcher
├── requirements.txt
├── Dockerfile
├── models/cnn_best.keras   <- your model file goes here
├── tests/test_predict.py
└── app/
    ├── main.py             routes: / (frontend), /health, /classes,
    │                       /disease-info, /predict, /docs
    ├── model_loader.py
    ├── preprocess.py
    ├── data/               class_names.json + disease_info.json
    └── static/             frontend: index.html, styles.css, app.js
```

## 3. API

| Endpoint | What it does |
|---|---|
| `GET /` | SaNura frontend (static, same origin) |
| `GET /health` | `{"status":"ok","model_loaded":true/false,"app":"SaNura"}` |
| `GET /classes` | All 38 classes with plant + condition |
| `GET /disease-info` | Full disease knowledge base (library UI) |
| `POST /predict` | Multipart form, field name `file` (JPG/PNG/WebP, max 8 MB) |

`/predict` response: `prediction`, `plant`, `condition`, `confidence`,
`low_confidence` (true if confidence < 0.60), `top3`, `info`
(cause/symptoms/treatment/prevention), `warning`, `disclaimer`.

## 4. Preprocessing — ekta boro warning

The training notebook has `Rescaling(1./255)` **inside** the model.
So the API sends raw 0-255 float32 pixels resized to 224x224 RGB.
**Do NOT divide by 255 in preprocessing** — see `app/preprocess.py`.

Class order in `app/data/class_names.json` matches the notebook's
LabelEncoder order exactly. Order change korle prediction ulta-palta hobe.

## 5. Tests (TensorFlow charai cholbe)

```bash
pip install fastapi httpx pillow numpy python-multipart pytest
pytest -q
```

Tests use a stub model, so they pass before you add `cnn_best.keras`.

## 6. Deploy

- **Hugging Face Spaces**: create a Docker Space, push this `backend/`
  folder (including `models/cnn_best.keras`); the frontend in
  `app/static/` goes with it and is served at the Space root. The Dockerfile listens
  on port 7860, which Spaces expects.
- **Render / Railway / Fly.io**: deploy the Dockerfile; the platform's
  `$PORT` is honoured. TensorFlow is heavy — free tiers may be slow
  or run out of memory; converting to ONNX/TFLite later will help.

Production-e CORS `allow_origins=["*"]` change kore sudhu tomar
frontend domain dao (see `app/main.py`).

## Disclaimer

SaNura gives AI-based suggestions, not a professional diagnosis.
For severe or uncertain cases, consult a local agricultural extension
officer. Always follow pesticide label instructions and local regulations.
Disease info should be reviewed against local extension guidance before launch.
