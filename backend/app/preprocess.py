"""Image preprocessing for SaNura.

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
CRITICAL — DO NOT DIVIDE BY 255 HERE.

The training notebook puts ``Rescaling(1./255)`` INSIDE the Keras model
as its first layer. The model therefore expects raw pixel values in the
range 0-255 (float32). If you also divide by 255 in preprocessing, the
model receives values in 0-1/255 and predictions will be garbage.
Preprocessing here is ONLY: convert to RGB, resize to 224x224, float32.
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
"""

import io

import numpy as np
from PIL import Image

IMG_SIZE = (224, 224)  # (width, height) — must match training input 224x224x3


def preprocess(image_bytes: bytes) -> np.ndarray:
    """Turn raw image bytes into a model-ready batch array.

    Returns shape (1, 224, 224, 3), dtype float32, values 0-255.
    Raises whatever PIL raises for corrupt/non-image data; the caller
    turns that into HTTP 400.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.asarray(img, dtype=np.float32)  # 0-255 — NO /255 (see header)
    return np.expand_dims(arr, axis=0)
