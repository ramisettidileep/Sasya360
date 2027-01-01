"""
leaf_detector.py
OpenCV heuristic gate that runs BEFORE the disease classifier.

Returns one of three verdicts so the frontend can show the right message:
    - "no_image"  -> camera/frame is blank, black, or otherwise empty
    - "not_leaf"  -> a real image, but it doesn't look like a leaf
    - "leaf"      -> looks like a leaf; safe to pass to the disease classifier

This is intentionally heuristic (color + shape based), not a trained model —
fast, needs no extra training data, and good enough as a first-pass gate.
It can be swapped for a trained binary classifier later without touching
any other module; just keep the same verify() function signature.
"""

import cv2
import numpy as np

from config import LEAF_PIXEL_RATIO_THRESHOLD, BLANK_FRAME_STD_THRESHOLD


def _skin_mask(image_bgr: np.ndarray) -> np.ndarray:
    """Detect human skin tones (in YCrCb space, the standard approach for
    skin detection) so they can be excluded from the leaf mask. Skin and
    'diseased brown leaf' hues overlap significantly in plain HSV, which
    is why photos of hands/faces were being misread as leaves."""
    ycrcb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2YCrCb)
    return cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127))


def _leaf_color_mask(image_bgr: np.ndarray, hsv_image: np.ndarray) -> np.ndarray:
    """Combine healthy-green and diseased (brown/yellow/black-spot) hue ranges,
    since a diseased leaf is often no longer predominantly green.
    Skin-tone pixels are explicitly excluded, since they otherwise overlap
    with the brown/yellow disease range and cause false positives on
    photos of people."""
    # Healthy green foliage
    green_mask = cv2.inRange(hsv_image, (30, 30, 20), (90, 255, 255))
    # Yellowing / early disease (chlorosis, blight edges)
    yellow_mask = cv2.inRange(hsv_image, (15, 30, 30), (35, 255, 255))
    # Brown / necrotic spots (low saturation browns, dark lesions)
    brown_mask = cv2.inRange(hsv_image, (5, 20, 15), (25, 200, 180))

    combined = cv2.bitwise_or(cv2.bitwise_or(green_mask, yellow_mask), brown_mask)

    skin = _skin_mask(image_bgr)
    combined = cv2.bitwise_and(combined, cv2.bitwise_not(skin))

    return combined


def verify(image_bgr: np.ndarray) -> dict:
    """
    image_bgr: OpenCV image (numpy array, BGR channel order)
    Returns: {"verdict": "no_image" | "not_leaf" | "leaf", "confidence": float, "leaf_ratio": float}
    """
    if image_bgr is None or image_bgr.size == 0:
        return {"verdict": "no_image", "confidence": 1.0, "leaf_ratio": 0.0}

    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    # Blank / near-uniform frame (camera pointed at nothing, lens cap, black screen, etc.)
    if float(gray.std()) < BLANK_FRAME_STD_THRESHOLD:
        return {"verdict": "no_image", "confidence": 1.0, "leaf_ratio": 0.0}

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    mask = _leaf_color_mask(image_bgr, hsv)

    # Clean up small noise in the mask
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    leaf_ratio = float(np.count_nonzero(mask)) / float(mask.size)

    # Shape check: does the largest leaf-colored region look organic (irregular),
    # rather than a hard-edged rectangle (screen, book page, box, etc.)?
    shape_score = 0.0
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)
        if area > 0:
            x, y, w, h = cv2.boundingRect(largest)
            bbox_area = max(w * h, 1)
            extent = area / bbox_area  # 1.0 = perfectly fills its bounding box (rectangle-like)
            # Leaves are irregular: extent is usually noticeably less than 1.0
            shape_score = 1.0 - min(extent, 1.0)

    confidence = min(1.0, (leaf_ratio * 2.5) * 0.7 + shape_score * 0.3)

    if leaf_ratio < LEAF_PIXEL_RATIO_THRESHOLD:
        return {"verdict": "not_leaf", "confidence": round(1.0 - confidence, 3), "leaf_ratio": round(leaf_ratio, 4)}

    return {"verdict": "leaf", "confidence": round(confidence, 3), "leaf_ratio": round(leaf_ratio, 4)}


def estimate_severity(image_bgr: np.ndarray) -> dict:
    """
    Rough severity estimate: what fraction of the leaf area looks diseased
    (brown/yellow/necrotic) vs healthy green. Only meaningful once verify()
    has already confirmed this is a leaf.
    Returns: {"severity_pct": float, "severity_label": str}
    """
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    healthy_mask = cv2.inRange(hsv, (30, 40, 30), (90, 255, 255))
    diseased_mask = cv2.bitwise_or(
        cv2.inRange(hsv, (15, 30, 30), (35, 255, 255)),   # yellowing
        cv2.inRange(hsv, (5, 20, 15), (25, 200, 180)),    # browning / necrosis
    )

    healthy_px = np.count_nonzero(healthy_mask)
    diseased_px = np.count_nonzero(diseased_mask)
    total_leaf_px = max(healthy_px + diseased_px, 1)

    severity_pct = round(100.0 * diseased_px / total_leaf_px, 1)

    if severity_pct < 10:
        label = "Minimal"
    elif severity_pct < 30:
        label = "Mild"
    elif severity_pct < 60:
        label = "Moderate"
    else:
        label = "Severe"

    return {"severity_pct": severity_pct, "severity_label": label}