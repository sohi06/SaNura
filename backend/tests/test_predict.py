"""Tests for the SaNura API using a stub model (no TensorFlow needed).

Run from backend/:  pytest -q
"""

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # backend/

from app import model_loader  # noqa: E402
from app.main import app  # noqa: E402
from app.preprocess import preprocess  # noqa: E402

client = TestClient(app)

LATE_BLIGHT_IDX = model_loader.class_names.index("Tomato___Late_blight")
EARLY_BLIGHT_IDX = model_loader.class_names.index("Tomato___Early_blight")
LEAF_MOLD_IDX = model_loader.class_names.index("Tomato___Leaf_Mold")


class StubModel:
    """Fake Keras model returning a fixed probability vector."""

    def __init__(self, probs):
        self.probs = np.asarray(probs, dtype=float)
        self.last_input = None

    def predict(self, x, verbose=0):
        self.last_input = x
        return np.array([self.probs])


def make_probs(top: dict[int, float]) -> np.ndarray:
    probs = np.full(38, 0.001)
    for idx, p in top.items():
        probs[idx] = p
    return probs / probs.sum()


def png_bytes(color=(40, 160, 60), size=(64, 64)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(autouse=True)
def reset_model():
    yield
    model_loader.set_model(None)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["app"] == "SaNura"
    assert isinstance(body["model_loaded"], bool)


def test_classes_returns_38_with_plant_and_condition():
    r = client.get("/classes")
    assert r.status_code == 200
    classes = r.json()
    assert len(classes) == 38
    assert classes[0]["label"] == "Apple___Apple_scab"
    assert classes[-1]["label"] == "Tomato___healthy"
    for c in classes:
        assert c["plant"] and c["condition"]
        assert isinstance(c["is_healthy"], bool)


def test_predict_success_shape_top3_and_info():
    stub = StubModel(make_probs({LATE_BLIGHT_IDX: 0.90, EARLY_BLIGHT_IDX: 0.05,
                                 LEAF_MOLD_IDX: 0.02}))
    model_loader.set_model(stub)

    r = client.post("/predict",
                    files={"file": ("leaf.png", png_bytes(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"] == "Tomato___Late_blight"
    assert body["plant"] == "Tomato"
    assert body["condition"] == "Late Blight"
    assert body["confidence"] > 0.60
    assert body["low_confidence"] is False
    assert body["warning"] is None
    assert len(body["top3"]) == 3
    assert body["top3"][0]["label"] == "Tomato___Late_blight"
    confs = [t["confidence"] for t in body["top3"]]
    assert confs == sorted(confs, reverse=True)
    for t in body["top3"]:
        assert t["plant"] and t["condition"]
    info = body["info"]
    assert info["is_healthy"] is False
    assert info["cause"] and info["symptoms"] and info["prevention"]
    assert info["treatment"]["organic"] and info["treatment"]["chemical"]

    # Preprocessing contract: 224x224x3 float32, values 0-255 (NO /255,
    # because Rescaling(1./255) is inside the trained model).
    x = stub.last_input
    assert x.shape == (1, 224, 224, 3)
    assert x.dtype == np.float32
    assert x.max() > 1.0  # would be <=1.0 if someone divided by 255


def test_predict_low_confidence_warning():
    stub = StubModel(make_probs({LATE_BLIGHT_IDX: 0.40, EARLY_BLIGHT_IDX: 0.30,
                                 LEAF_MOLD_IDX: 0.10}))
    model_loader.set_model(stub)

    r = client.post("/predict",
                    files={"file": ("leaf.png", png_bytes(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["confidence"] < 0.60
    assert body["low_confidence"] is True
    assert body["warning"]


def test_predict_wrong_content_type_400():
    model_loader.set_model(StubModel(make_probs({LATE_BLIGHT_IDX: 0.9})))
    r = client.post("/predict",
                    files={"file": ("notes.txt", b"hello", "text/plain")})
    assert r.status_code == 400


def test_predict_corrupt_image_400():
    model_loader.set_model(StubModel(make_probs({LATE_BLIGHT_IDX: 0.9})))
    r = client.post("/predict",
                    files={"file": ("leaf.png", b"not an image", "image/png")})
    assert r.status_code == 400


def test_predict_oversized_413():
    model_loader.set_model(StubModel(make_probs({LATE_BLIGHT_IDX: 0.9})))
    big = b"\x00" * (8 * 1024 * 1024 + 1)
    r = client.post("/predict",
                    files={"file": ("big.png", big, "image/png")})
    assert r.status_code == 413


def test_predict_missing_model_503(monkeypatch, tmp_path):
    model_loader.set_model(None)
    monkeypatch.setattr(model_loader, "MODEL_PATH", tmp_path / "cnn_best.keras")
    r = client.post("/predict",
                    files={"file": ("leaf.png", png_bytes(), "image/png")})
    assert r.status_code == 503
    assert "cnn_best.keras" in r.json()["detail"]
    assert "backend/models/" in r.json()["detail"]
    assert "cnn_best.h5" in r.json()["detail"]


def test_preprocess_shape_and_range():
    x = preprocess(png_bytes(color=(255, 128, 0)))
    assert x.shape == (1, 224, 224, 3)
    assert x.dtype == np.float32
    assert x.max() == 255.0  # NOT divided by 255


def test_frontend_served_at_root():
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "SaNura" in r.text
    assert "/static/app.js?v=" in r.text  # cache-busted
    assert "/static/styles.css?v=" in r.text  # cache-busted


def test_static_assets_served():
    for path, needle in [("/static/app.js", "/predict"),
                         ("/static/styles.css", ".drop-zone")]:
        r = client.get(path)
        assert r.status_code == 200, path
        assert needle in r.text
    # A class display rule must never override the hidden attribute
    # (empty modal/nav/logout blocking the page on load).
    css = client.get("/static/styles.css").text
    assert "[hidden]{display:none!important}" in css


def test_disease_info_returns_all_38():
    r = client.get("/disease-info")
    assert r.status_code == 200
    info = r.json()
    assert len(info) == 38
    late = info["Tomato___Late_blight"]
    assert late["plant"] == "Tomato"
    assert late["treatment"]["organic"] and late["treatment"]["chemical"]


def test_find_model_path_accepts_keras_zip(tmp_path):
    # Kaggle/Windows double extension: cnn_best.keras.zip must be found
    # as-is, without the user renaming anything.
    (tmp_path / "cnn_best.keras.zip").write_bytes(b"fake")
    assert model_loader._find_model_path(tmp_path).name == "cnn_best.keras.zip"
    # A properly named file still wins when both exist.
    (tmp_path / "cnn_best.keras").write_bytes(b"fake")
    assert model_loader._find_model_path(tmp_path).name == "cnn_best.keras"
