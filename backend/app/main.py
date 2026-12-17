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

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import auth, model_loader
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

PHARMA_DISCLAIMER = (
    "Compound and medicinal-use information is for research/education "
    "only and is not medical advice. Traditional uses are labelled as "
    "such; consult a qualified pharmacist or physician before using any "
    "plant preparation."
)

_PROFILES_PATH = Path(__file__).resolve().parent / "data" / "plant_profiles.json"
plant_profiles: dict = json.loads(_PROFILES_PATH.read_text(encoding="utf-8"))

# Friendly aliases -> profile key (keys match disease_info plant names).
_PROFILE_ALIASES = {
    "bell pepper": "Pepper, bell",
    "pepper": "Pepper, bell",
    "capsicum": "Pepper, bell",
    "corn": "Corn (maize)",
    "maize": "Corn (maize)",
    "cherry": "Cherry (including sour)",
    "sour cherry": "Cherry (including sour)",
}


def find_profile(plant: str) -> dict | None:
    if plant in plant_profiles:
        return plant_profiles[plant]
    key = _PROFILE_ALIASES.get(plant.strip().lower())
    if key:
        return plant_profiles[key]
    for name, profile in plant_profiles.items():
        if name.lower() == plant.strip().lower():
            return profile
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    auth.init_db()  # accounts + My Garden tables, demo users seeded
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



# ------------------------------------------------------------------- auth

class SignupBody(BaseModel):
    name: str
    email: str
    password: str
    role: str  # "farmer" (chadkrishi) or "pharmacist"


class LoginBody(BaseModel):
    email: str
    password: str


class VerifyBody(BaseModel):
    email: str
    code: str


class ResendBody(BaseModel):
    email: str


def _auth_error(e: auth.AuthError):
    """Auth error as JSON; includes machine-readable code when present
    (e.g. email_not_verified so the frontend can show the verify step)."""
    body = {"detail": e.detail}
    if e.code:
        body["code"] = e.code
    return JSONResponse(status_code=e.status, content=body)


def _bearer(authorization: str | None) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return None


def current_user(authorization: str | None = Header(default=None)) -> dict:
    user = auth.user_for_token(_bearer(authorization))
    if user is None:
        raise HTTPException(status_code=401, detail="Please log in first.")
    return user


@app.post("/auth/signup", status_code=201)
def signup(body: SignupBody):
    """Creates an unverified account; a 6-digit code is emailed (or
    printed to the server console in local dev without SMTP). The
    account only activates via POST /auth/verify."""
    try:
        return auth.signup(body.name, body.email, body.password, body.role)
    except auth.AuthError as e:
        return _auth_error(e)


@app.post("/auth/verify")
def verify(body: VerifyBody):
    try:
        return auth.verify_email(body.email, body.code)
    except auth.AuthError as e:
        return _auth_error(e)


@app.post("/auth/resend")
def resend(body: ResendBody):
    try:
        return auth.resend_verification(body.email)
    except auth.AuthError as e:
        return _auth_error(e)


@app.post("/auth/login")
def login(body: LoginBody):
    try:
        return auth.login(body.email, body.password)
    except auth.AuthError as e:
        return _auth_error(e)


@app.post("/auth/logout")
def logout(authorization: str | None = Header(default=None)):
    auth.logout(_bearer(authorization))
    return {"status": "ok"}


@app.get("/auth/me")
def me(user: dict = Depends(current_user)):
    return user


# ---------------------------------------------------------- plant profiles

@app.get("/plant-profiles")
def plant_profiles_all():
    """Pharmacist knowledge base: compounds, medicines, care (14 crops)."""
    return {"profiles": list(plant_profiles.values()),
            "disclaimer": PHARMA_DISCLAIMER}


@app.get("/plant-profiles/{plant}")
def plant_profile_one(plant: str):
    profile = find_profile(plant)
    if profile is None:
        raise HTTPException(status_code=404, detail=f"No plant profile for '{plant}'.")
    return {**profile, "disclaimer": PHARMA_DISCLAIMER}


# --------------------------------------------------------------- My Garden

class GardenBody(BaseModel):
    plant_name: str
    crop_type: str = "Custom"
    planted_date: str | None = None
    location: str | None = None
    note: str | None = None


@app.get("/garden")
def garden_list(user: dict = Depends(current_user)):
    return auth.list_garden(user["id"])


@app.post("/garden", status_code=201)
def garden_add(body: GardenBody, user: dict = Depends(current_user)):
    try:
        return auth.add_garden_plant(
            user["id"], body.plant_name, body.crop_type,
            body.planted_date, body.location, body.note,
        )
    except auth.AuthError as e:
        raise HTTPException(status_code=e.status, detail=e.detail)


@app.delete("/garden/{plant_id}")
def garden_delete(plant_id: int, user: dict = Depends(current_user)):
    if not auth.delete_garden_plant(user["id"], plant_id):
        raise HTTPException(status_code=404, detail="Plant not found in your garden.")
    return {"status": "deleted", "id": plant_id}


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
        "plant_profile": find_profile(best["plant"]),
        "pharma_disclaimer": PHARMA_DISCLAIMER,
        "warning": (
            "Low confidence — retake the photo (single leaf, good light, "
            "plain background) or consult an expert."
            if low_confidence
            else None
        ),
        "disclaimer": DISCLAIMER,
    }
