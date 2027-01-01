"""
main.py
Sasya360 backend — FastAPI app. Routes only; all real logic lives in
services/ so each capability can be developed, tested, and swapped
independently.

Run:
    uvicorn main:app --reload --port 8000
"""

import logging
from typing import Optional

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware

from config import ALLOWED_ORIGINS
from services import leaf_detector, disease_classifier, info_service, location_service, weather_service

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s: %(message)s")

app = FastAPI(title="Sasya360 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _decode_image(file_bytes: bytes) -> Optional[np.ndarray]:
    arr = np.frombuffer(file_bytes, np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return image


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Sasya360"}


@app.post("/api/scan")
async def scan(
    image: UploadFile = File(...),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
):
    """
    Full pipeline: leaf verification -> disease classification ->
    disease info + pesticides -> (optional) weather advisory ->
    (optional) nearby shops, when lat/lon are provided.
    """
    file_bytes = await image.read()
    frame = _decode_image(file_bytes)

    if frame is None:
        return {"status": "no_image", "message": "Couldn't read the image. Please try again."}

    gate = leaf_detector.verify(frame)

    if gate["verdict"] == "no_image":
        return {"status": "no_image", "message": "No image detected. Point the camera at a leaf and try again."}

    if gate["verdict"] == "not_leaf":
        return {
            "status": "not_leaf",
            "message": "This doesn't look like a leaf. Please show a clear photo of a single leaf.",
            "detail": gate,
        }

    # Looks like a leaf — run the real pipeline
    prediction = disease_classifier.predict(frame)
    severity = leaf_detector.estimate_severity(frame)
    details = info_service.get_disease_details(prediction["label"])

    response = {
        "status": "ok",
        "leaf_check": gate,
        "prediction": prediction,
        "severity": severity,
        "details": details,
    }

    if lat is not None and lon is not None:
        response["weather_advisory"] = weather_service.get_spray_advisory(lat, lon)
        response["nearby_shops"] = location_service.get_nearby_shops(lat, lon)
        logging.getLogger("sasya360.main").info(
            f"lat={lat} lon={lon} -> {len(response['nearby_shops'])} shop(s) returned "
            f"(mock={response['nearby_shops'][0].get('is_mock') if response['nearby_shops'] else 'n/a'})"
        )
    else:
        logging.getLogger("sasya360.main").info(
            "No lat/lon received from frontend — weather/shops skipped entirely. "
            "This means the browser never sent location, not a backend/API issue."
        )

    return response