# SaNura — Plant Leaf Disease Detection

Upload a leaf photo, get the plant, its condition (healthy or disease),
a confidence score with top-3 predictions, plus cause, symptoms,
organic + chemical treatment, and prevention tips.
Model: custom CNN trained on PlantVillage, 38 classes, 14 crops.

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
    ├── tests/
    │   └── test_predict.py
    └── app/
        ├── main.py            ← FastAPI app: frontend + API routes
        ├── model_loader.py    ← loads the Keras model once
        ├── preprocess.py      ← 224×224 RGB, 0–255 (do NOT divide by 255)
        ├── data/
        │   ├── class_names.json    ← 38 labels in training order
        │   └── disease_info.json   ← cause/symptoms/treatment/prevention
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
| `POST /predict` | Multipart form, field `file` (JPG/PNG/WebP, max 8 MB) |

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

Notun version ashle tomar computer-e:

```bat
cd /d D:\sanura
git pull
cd backend
run.bat
```

Model file-ta ekbar-i `backend\models\cnn_best.keras`-te bosate hobe;
erpor prottek update shudhu `git pull`.

## Deploy

- **Hugging Face Spaces (free, shohoj):** Docker Space baniye
  `backend/` folder-er vitore ja ache sob push koro (model file shoho).
  Frontend-o sathei jabe, karon ota `backend/app/static/`-e ache.
  `backend/README.md`-te Space config (`sdk: docker`, `app_port: 7860`)
  age thekei bosano ache.
- **Render / Railway:** Dockerfile diye deploy koro; `$PORT` auto
  neya hobe. TensorFlow bhari, free tier-e slow hote pare — pore
  ONNX/TFLite-e convert korle halka hobe.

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
