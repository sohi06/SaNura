"""SaNura — Plant Leaf Disease Detection (FastAPI, frontend included).

Run from the backend/ folder:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/ for the SaNura app (frontend is
served by this same server from app/static/), or
http://127.0.0.1:8000/docs for the API documentation.

Drop the trained checkpoint at backend/models/cnn_best.keras
(or cnn_best.h5 — both are accepted).
Without it, /predict returns 503 (no fake predictions, ever).
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import model_loader
from .model_loader import class_names, disease_info
from .preprocess import preprocess

logger = logging.getLogger("sanura")

CONF_THRESHOLD = 0.60
MAX_SIZE = 8 * 1024 * 1024  # 8 MB
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}

DISCLAIMER = (
    "SaNura gives AI-based suggestions, not a professional diagnosis. "
    "For severe or uncertain cases, consult a local agricultural "
    "extension officer."
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the model once at startup if the file is present.
    if model_loader.model_file_exists():
        model_loader.get_model()
    else:
        logger.warning(
            "Model file not found at %s — /predict will return 503 "
            "until cnn_best.keras (or cnn_best.h5) is placed there.",
            model_loader.MODEL_PATH,
        )
    yield


app = FastAPI(title="SaNura — Plant Leaf Disease Detection", lifespan=lifespan)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# CORS: allow-all is for local development only.
# TODO(production): restrict allow_origins to your frontend domain(s).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def split_label(label: str) -> tuple[str, str]:
    """'Tomato___Late_blight' -> ('Tomato', 'Late blight').

    Prefers the friendly plant/condition names from disease_info.json.
    """
    info = disease_info.get(label)
    if info:
        return info["plant"], info["condition"]
    plant, _, condition = label.partition("___")
    return plant.replace("_", " "), condition.replace("_", " ")


@app.get("/", include_in_schema=False)
def root():
    """Serve the SaNura frontend (same origin as the API)."""
    return FileResponse(STATIC_DIR / "index.html", media_type="text/html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": model_loader.is_model_loaded(),
        "app": "SaNura",
    }


@app.get("/classes")
def classes():
    result = []
    for label in class_names:
        plant, condition = split_label(label)
        info = disease_info.get(label, {})
        result.append(
            {
                "label": label,
                "plant": plant,
                "condition": condition,
                "is_healthy": info.get("is_healthy", condition.lower() == "healthy"),
            }
        )
    return result


@app.get("/disease-info")
def disease_info_all():
    """Full disease knowledge base for all 38 classes (library UI)."""
    return disease_info


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Upload a JPG, PNG, or WebP image.",
        )

    data = await file.read()
    if len(data) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image too large (max 8 MB).",
        )

    try:
        x = preprocess(data)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read the image. Please upload a valid JPG, PNG, or WebP leaf photo.",
        )

    model = model_loader.get_model()
    if model is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "Model not loaded. Place the trained checkpoint file "
                "'cnn_best.keras' (or 'cnn_best.h5') at backend/models/ "
                f"(expected path: {model_loader.MODEL_PATH}) and restart the server."
            ),
        )

    probs = np.asarray(model.predict(x, verbose=0)[0], dtype=float)
    top3_idx = np.argsort(probs)[::-1][:3]

    top3 = []
    for i in top3_idx:
        label = class_names[int(i)]
        plant, condition = split_label(label)
        top3.append(
            {
                "label": label,
                "plant": plant,
                "condition": condition,
                "confidence": float(probs[int(i)]),
            }
        )

    best = top3[0]
    low_confidence = best["confidence"] < CONF_THRESHOLD
    return {
        "prediction": best["label"],
        "plant": best["plant"],
        "condition": best["condition"],
        "confidence": best["confidence"],
        "low_confidence": low_confidence,
        "top3": top3,
        "info": disease_info.get(best["label"]),
        "warning": (
            "Low confidence — retake the photo (single leaf, good light, "
            "plain background) or consult an expert."
            if low_confidence
            else None
        ),
        "disclaimer": DISCLAIMER,
    }
