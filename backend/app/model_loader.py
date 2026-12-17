"""Model + knowledge-base loading for SaNura.

TensorFlow is imported ONLY when the model file actually exists, so the
API, /health, /classes and the test-suite all work on machines without
TensorFlow installed. The model is loaded once and cached in memory.
"""

import json
import logging
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

logger = logging.getLogger("sanura")

APP_DIR = Path(__file__).resolve().parent          # backend/app/
BACKEND_DIR = APP_DIR.parent                        # backend/
DATA_DIR = APP_DIR / "data"

# Expected checkpoint location: backend/models/cnn_best.keras
# A legacy cnn_best.h5 in the same folder is also accepted automatically.
# (override with the SANURA_MODEL_PATH environment variable if needed)
def _find_model_path(models_dir: Path | None = None) -> Path:
    if models_dir is None:
        env_path = os.environ.get("SANURA_MODEL_PATH")
        if env_path:
            return Path(env_path)
        models_dir = BACKEND_DIR / "models"
    for candidate in (
        models_dir / "cnn_best.keras",
        # Windows/Kaggle often leaves a double extension. A .keras file
        # IS a zip archive, so cnn_best.keras.zip is the same model --
        # accept it as-is instead of making the user rename it.
        models_dir / "cnn_best.keras.zip",
        models_dir / "cnn_best.h5",
        # Unzipped .keras: a folder with config.json, metadata.json,
        # model.weights.h5 (Kaggle sometimes downloads it this way).
        models_dir / "cnn_best",
        models_dir / "model.weights.h5",
    ):
        if candidate.is_file() or candidate.is_dir():
            return candidate
    return models_dir / "cnn_best.keras"


MODEL_PATH = _find_model_path()

with open(DATA_DIR / "class_names.json", encoding="utf-8") as f:
    class_names: list[str] = json.load(f)

with open(DATA_DIR / "disease_info.json", encoding="utf-8") as f:
    disease_info: dict = json.load(f)

_model = None
_load_failed = False


def model_file_exists() -> bool:
    return MODEL_PATH.is_file() or MODEL_PATH.is_dir()


def _keras_archive_from_folder(folder: Path) -> Path:
    """Zip an unzipped .keras folder back into a .keras archive.

    A .keras file is just a zip containing config.json, metadata.json
    and model.weights.h5 at its root.
    """
    fd, tmp = tempfile.mkstemp(suffix=".keras")
    os.close(fd)
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in ("config.json", "metadata.json", "model.weights.h5"):
            f = folder / name
            if f.is_file():
                zf.write(f, arcname=name)
    return Path(tmp)


def is_model_loaded() -> bool:
    return _model is not None


def _build_cnn(tf):
    """Rebuild the exact CNN from the training notebook.

    Used when the checkpoint is a weights-only .h5 file
    ("No model config found in the file"): the architecture is known,
    so we recreate it and load the weights into it.
    """
    layers, models = tf.keras.layers, tf.keras.models
    return models.Sequential(
        [
            layers.Input(shape=(224, 224, 3)),
            layers.Rescaling(1.0 / 255),
            layers.Conv2D(32, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(128, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(256, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Flatten(),
            layers.Dense(256, activation="relu"),
            layers.Dropout(0.5),
            layers.Dense(len(class_names), activation="softmax"),
        ]
    )


def _load_model(tf):
    # Unzipped .keras folder, or model.weights.h5 with config.json beside it:
    # re-zip into a .keras archive and load that (full model, exact config).
    folder = None
    if MODEL_PATH.is_dir():
        folder = MODEL_PATH
    elif MODEL_PATH.name == "model.weights.h5" and (
        MODEL_PATH.parent / "config.json"
    ).is_file():
        folder = MODEL_PATH.parent
    if folder is not None:
        archive = _keras_archive_from_folder(folder)
        logger.info("Re-zipped unzipped .keras folder %s -> %s", folder, archive)
        return tf.keras.models.load_model(str(archive), compile=False)
    load_path = MODEL_PATH
    if MODEL_PATH.name.endswith(".keras.zip"):
        # Keras checks the extension, so hand it a .keras-named copy.
        fd, tmp = tempfile.mkstemp(suffix=".keras")
        os.close(fd)
        shutil.copyfile(MODEL_PATH, tmp)
        load_path = Path(tmp)
        logger.info("Loading %s via temporary copy %s", MODEL_PATH, load_path)
    try:
        # compile=False: inference only, avoids legacy .h5 optimizer issues.
        return tf.keras.models.load_model(str(load_path), compile=False)
    except Exception:
        logger.warning(
            "Full-model load failed for %s — trying weights-only load "
            "with the notebook CNN architecture.",
            MODEL_PATH,
        )
        model = _build_cnn(tf)
        model.load_weights(str(load_path))
        logger.info("Loaded weights-only checkpoint into rebuilt CNN.")
        return model


def get_model():
    """Return the loaded Keras model, or None if the file is missing.

    Loads (and warms up) the model on first call, then caches it.
    """
    global _model, _load_failed
    if _model is not None:
        return _model
    if _load_failed or not model_file_exists():
        return None
    try:
        import tensorflow as tf  # imported lazily — only when model exists

        logger.info("Loading SaNura model from %s", MODEL_PATH)
        _model = _load_model(tf)
        # Warm-up so the first real request is not slow (guarded).
        try:
            import numpy as np

            _model.predict(np.zeros((1, 224, 224, 3), dtype=np.float32), verbose=0)
        except Exception:  # warm-up failure must not break serving
            logger.exception("Model warm-up failed (continuing anyway)")
    except Exception:
        logger.exception("Failed to load model from %s", MODEL_PATH)
        _load_failed = True
        _model = None
    return _model


def set_model(model) -> None:
    """Inject a model object (used by tests with a stub/fake model)."""
    global _model, _load_failed
    _model = model
    _load_failed = False
