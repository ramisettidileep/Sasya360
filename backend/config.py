"""
config.py
All environment-driven settings live here so every service reads from
one place. Swap models, keys, or paths without touching service code.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"

# --- Disease classification model ---
MODEL_PATH = Path(os.getenv("SASYA_MODEL_PATH", MODELS_DIR / "plant_disease_efficientnetb0_final.keras"))
CLASS_INDICES_PATH = Path(os.getenv("SASYA_CLASS_INDICES_PATH", MODELS_DIR / "class_indices.json"))
DISEASE_INFO_PATH = Path(os.getenv("SASYA_DISEASE_INFO_PATH", MODELS_DIR / "disease_info.json"))
IMG_SIZE = (224, 224)

# --- Leaf verification (OpenCV heuristic gate) ---
# Fraction of pixels that must fall in leaf-like hue ranges to accept the image as a leaf
LEAF_PIXEL_RATIO_THRESHOLD = float(os.getenv("SASYA_LEAF_RATIO_THRESHOLD", 0.12))
# Below this grayscale standard deviation, treat the frame as blank/no image
BLANK_FRAME_STD_THRESHOLD = float(os.getenv("SASYA_BLANK_STD_THRESHOLD", 6.0))

# --- Location service (nearby agri-input shops) ---
GOOGLE_MAPS_API_KEY = "AIzaSyCJmbcMkQ69Ux7I7Sc7ZxHGX71Is4WuR84"  # empty -> falls back to mock data
SHOP_SEARCH_RADIUS_METERS = int(os.getenv("SASYA_SHOP_RADIUS_M", 5000))
SHOP_SEARCH_KEYWORD = os.getenv("SASYA_SHOP_KEYWORD", "pesticide agro store")

# --- Weather advisory (Open-Meteo — free, no API key required) ---
WEATHER_API_BASE = "https://api.open-meteo.com/v1/forecast"

# --- CORS ---
# Loosened for local demo/expo use. Tighten this before any real deployment.
ALLOWED_ORIGINS = ["*"]
