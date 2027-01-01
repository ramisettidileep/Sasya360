"""
info_service.py
Serves disease descriptions/treatment text (from disease_info.json) plus
structured pesticide suggestions, derived from the disease's pathogen
category (fungal / bacterial / viral / pest / healthy).

Keeping the pesticide catalog separate from disease_info.json means you
can improve pesticide recommendations independently of the disease
descriptions, and later swap this whole module for a real product
database / shopping API without touching the classifier or the UI.
"""

import json
import re

from config import DISEASE_INFO_PATH

_disease_info = None

# Generic, safety-conscious pesticide guidance by pathogen category.
# Deliberately generic (active-ingredient class, not specific brand names)
# since exact product availability varies by region — a shop-lookup
# integration can layer specific in-stock products on top of this later.
_PESTICIDE_CATALOG = {
    "fungal": {
        "chemical": [
            {"name": "Mancozeb-based fungicide", "note": "Broad-spectrum protectant; apply before/at first symptoms."},
            {"name": "Copper oxychloride fungicide", "note": "Effective on many leaf spot and blight fungi."},
        ],
        "organic": [
            {"name": "Neem oil spray", "note": "Mild fungicidal/insecticidal effect; safe re-entry interval."},
            {"name": "Baking soda + horticultural oil solution", "note": "Home-mixable option for mild powdery mildew."},
        ],
    },
    "bacterial": {
        "chemical": [
            {"name": "Copper-based bactericide (e.g. copper hydroxide)", "note": "Apply preventively; resistance can build with overuse."},
            {"name": "Streptomycin-based spray", "note": "Where locally approved; follow pre-harvest interval strictly."},
        ],
        "organic": [
            {"name": "Copper soap fungicide/bactericide", "note": "OMRI-listed organic option in many regions."},
        ],
    },
    "viral": {
        "chemical": [
            {"name": "Insecticide targeting the vector (e.g. imidacloprid for whiteflies/aphids)", "note": "Controls spread, does not cure infected plants."},
        ],
        "organic": [
            {"name": "Neem oil (vector control)", "note": "Reduces whitefly/aphid populations that spread the virus."},
            {"name": "Yellow sticky traps", "note": "Non-chemical vector monitoring and reduction."},
        ],
    },
    "pest": {
        "chemical": [
            {"name": "Miticide (e.g. abamectin) for mite infestations", "note": "Rotate active ingredients to avoid resistance."},
        ],
        "organic": [
            {"name": "Insecticidal soap", "note": "Effective on soft-bodied pests like mites and aphids."},
            {"name": "Neem oil spray", "note": "Disrupts pest feeding and reproduction."},
        ],
    },
    "healthy": {
        "chemical": [],
        "organic": [
            {"name": "No treatment needed", "note": "Continue routine monitoring."},
        ],
    },
}

_SAFETY_NOTE = (
    "Always read the product label, wear recommended protective equipment, "
    "and respect the pre-harvest interval before consuming treated produce. "
    "For exact dosage, consult your local agricultural extension officer."
)


def _load_disease_info():
    global _disease_info
    if _disease_info is None:
        with open(DISEASE_INFO_PATH) as f:
            _disease_info = json.load(f)
    return _disease_info


def _infer_category(disease_key: str) -> str:
    key = disease_key.lower()
    if "healthy" in key:
        return "healthy"
    if "virus" in key or "viral" in key:
        return "viral"
    if "mite" in key or "spider" in key:
        return "pest"
    if "bacterial" in key or "haunglongbing" in key or "citrus_greening" in key:
        return "bacterial"
    # scab, rot, rust, blight, spot, mildew, mold -> fungal (the common case)
    if re.search(r"scab|rot|rust|blight|spot|mildew|mold|esca", key):
        return "fungal"
    return "fungal"  # sensible default; most leaf diseases in this dataset are fungal


def get_disease_details(disease_key: str) -> dict:
    """
    Returns the combined details block for a predicted disease label:
    description, general treatment text, category, and pesticide
    suggestions. Uses disease-specific pesticide data from
    disease_info.json when available (the normal case), falling back
    to the generic category catalog only if a specific entry is missing.
    """
    info = _load_disease_info()
    base = info.get(disease_key, {
        "description": "No description available for this class yet.",
        "treatment": "Consult a local agricultural expert for guidance.",
    })
    category = _infer_category(disease_key)

    pesticides = base.get("pesticides")
    if not pesticides:
        pesticides = _PESTICIDE_CATALOG.get(category, _PESTICIDE_CATALOG["fungal"])

    return {
        "disease_key": disease_key,
        "display_name": disease_key.replace("___", " — ").replace("_", " "),
        "description": base.get("description", ""),
        "treatment": base.get("treatment", ""),
        "category": category,
        "pesticides": {
            "chemical": pesticides.get("chemical", []),
            "organic": pesticides.get("organic", []),
        },
        "safety_note": _SAFETY_NOTE if category != "healthy" else None,
    }