"""
disease_classifier.py
Loads the trained Sasya360 model once and exposes predict().
Swap in a retrained model by changing MODEL_PATH in config.py — nothing
else in the app needs to change.
"""

import json

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.efficientnet import preprocess_input

from config import MODEL_PATH, CLASS_INDICES_PATH, IMG_SIZE

_model = None
_idx_to_class = None


def _load():
    global _model, _idx_to_class
    if _model is None:
        _model = tf.keras.models.load_model(MODEL_PATH)
        with open(CLASS_INDICES_PATH) as f:
            class_indices = json.load(f)
        _idx_to_class = {v: k for k, v in class_indices.items()}
    return _model, _idx_to_class


def predict(image_bgr: np.ndarray, top_k: int = 3) -> dict:
    """
    image_bgr: OpenCV image (numpy array, BGR)
    Returns: {"label": str, "confidence": float, "top_k": [{"label", "confidence"}, ...]}
    """
    model, idx_to_class = _load()

    # BGR (OpenCV) -> RGB (Keras/EfficientNet expects RGB)
    image_rgb = image_bgr[:, :, ::-1]
    resized = tf.image.resize(image_rgb, IMG_SIZE).numpy()
    batch = preprocess_input(np.expand_dims(resized, axis=0))

    preds = model.predict(batch, verbose=0)[0]
    top_indices = preds.argsort()[-top_k:][::-1]

    top_k_results = [
        {"label": idx_to_class[i], "confidence": float(preds[i])} for i in top_indices
    ]

    return {
        "label": top_k_results[0]["label"],
        "confidence": top_k_results[0]["confidence"],
        "top_k": top_k_results,
    }
