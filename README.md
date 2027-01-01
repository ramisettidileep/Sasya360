# Sasya360 — Crop Disease Diagnosis for Farmers

A camera-first tool: a farmer shows a leaf, Sasya360 verifies it's actually
a leaf, identifies the disease, explains it, suggests organic and chemical
treatment, checks whether it's safe to spray today, and finds nearby agri
shops.

## Architecture

```
backend/    FastAPI — REST API, each capability is an independent service
frontend/   Plain HTML/CSS/JS — no framework lock-in, camera capture, i18n
```

Every backend capability lives in its own file under `backend/services/`.
Swap any one of them (a better leaf detector, a different location
provider, a retrained model) without touching the others.

## Setup

### 1. Add your trained model

Copy these three files from your training run into `backend/models/`:
- `plant_disease_efficientnetb0_final.keras`
- `class_indices.json`

`disease_info.json` is already included with descriptions for all 38
classes — extend it if you add new disease classes.

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Optional — for real nearby-shop results instead of demo placeholder data,
set an environment variable before starting the server:
```bash
export GOOGLE_MAPS_API_KEY="your-key-here"
```
Without it, the shop lookup returns clearly-labeled mock data so the demo
still works end-to-end.

### 3. Frontend

No build step — just serve the folder. From the `frontend/` directory:
```bash
python3 -m http.server 5500
```
Then open `http://localhost:5500` in your browser.

(Opening `index.html` directly via `file://` will NOT work — camera
access and API calls require a real HTTP server, hence the command above.)

### 4. Allow camera + location access

Your browser will prompt for camera permission (needed to scan a leaf)
and location permission (needed for weather advisory + nearby shops).
Both are optional — you can still use "Upload photo" without a camera,
and results still show without location, just without those two sections.

## What's built vs. what's next

**Built now (core pipeline):**
- OpenCV-based leaf verification (no-image / not-a-leaf / leaf gate)
- Disease classification via your trained EfficientNetB0 model
- Rough severity estimate (% of leaf area that looks diseased)
- Organic + chemical pesticide suggestions by disease category
- Weather-based spraying advisory (free API, no key needed)
- Nearby agri shop lookup (Google Places, with mock fallback)
- English / Telugu / Hindi UI language switch

**Good next steps, discussed but intentionally deferred:**
- Native/PWA app for real offline field use (this version needs a live
  backend connection)
- Replace the OpenCV leaf-check heuristic with a trained leaf/not-leaf
  classifier for higher accuracy
- Native-speaker review of the Telugu/Hindi translations before any
  real farmer-facing deployment
- Voice output for diagnosis + precautions
- Real pesticide product photos/prices (currently text-only
  recommendations by category — a shopping API integration would slot
  into `services/info_service.py`)

## A safety note

Pesticide suggestions are general guidance by disease category, not
exact dosages — the UI includes a safety note directing farmers to
confirm exact dosage with a local agricultural extension officer. Please
keep this framing if you extend it; incorrect pesticide dosage advice
has real consequences.
