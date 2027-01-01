/* ============================================================
   Sasya360 frontend logic
   No framework — vanilla JS so this stays easy to swap/extend.
   Talks to the FastAPI backend at API_BASE.
   ============================================================ */

const API_BASE = "http://localhost:8000";

// NOTE: Telugu/Hindi strings below are a first-pass translation for the
// demo. Have a native speaker review before real farmer-facing use.
const I18N = {
  en: {
    eyebrow: "Point. Scan. Protect.",
    heroTitle: "Show me the leaf.",
    heroSub: "Sasya360 reads the leaf, names the disease, and tells you exactly what to do about it — in under a second.",
    capture: "Capture leaf",
    upload: "Upload photo",
    retry: "Scan another",
    diagnosisLabel: "Diagnosis",
    severity: "Severity",
    precautionsTitle: "Precautions",
    weatherTitle: "Spraying conditions",
    weatherPending: "Share your location to check spraying conditions.",
    pesticidesTitle: "Suggested treatment",
    organic: "Organic option",
    chemical: "Chemical option",
    shopsTitle: "Nearby agri shops",
    shopsPending: "Share your location to find nearby shops.",
    footerTag: "Full-circle care for every crop.",
    noImage: "No image detected. Point the camera at a leaf and try again.",
    notLeaf: "This doesn't look like a leaf. Try a clearer, closer photo.",
    scanning: "Reading the leaf…",
    healthyMsg: "No disease detected — this leaf looks healthy.",
  },
  te: {
    eyebrow: "చూపండి. స్కాన్ చేయండి. రక్షించండి.",
    heroTitle: "ఆకు చూపించండి.",
    heroSub: "Sasya360 ఆకును చదివి, వ్యాధిని గుర్తించి, ఏం చేయాలో చెబుతుంది.",
    capture: "ఆకును తీయండి",
    upload: "ఫోటో అప్‌లోడ్ చేయండి",
    retry: "మళ్ళీ స్కాన్ చేయండి",
    diagnosisLabel: "నిర్ధారణ",
    severity: "తీవ్రత",
    precautionsTitle: "జాగ్రత్తలు",
    weatherTitle: "పిచికారీ పరిస్థితులు",
    weatherPending: "పిచికారీ పరిస్థితులను తెలుసుకోవడానికి మీ లొకేషన్ షేర్ చేయండి.",
    pesticidesTitle: "సూచించిన చికిత్స",
    organic: "సేంద్రియ ఎంపిక",
    chemical: "రసాయన ఎంపిక",
    shopsTitle: "సమీప దుకాణాలు",
    shopsPending: "సమీప దుకాణాలను కనుగొనడానికి మీ లొకేషన్ షేర్ చేయండి.",
    footerTag: "ప్రతి పంటకూ పూర్తి రక్షణ.",
    noImage: "చిత్రం కనిపించలేదు. కెమెరాను ఆకు వైపు చూపించి మళ్ళీ ప్రయత్నించండి.",
    notLeaf: "ఇది ఆకులా కనిపించడం లేదు. స్పష్టమైన ఫోటో తీయండి.",
    scanning: "ఆకును చదువుతోంది…",
    healthyMsg: "వ్యాధి కనిపించలేదు — ఈ ఆకు ఆరోగ్యంగా ఉంది.",
  },
  hi: {
    eyebrow: "दिखाएं। स्कैन करें। सुरक्षित करें।",
    heroTitle: "पत्ता दिखाइए।",
    heroSub: "Sasya360 पत्ते को पढ़कर बीमारी बताता है और सही उपाय सुझाता है।",
    capture: "पत्ता कैप्चर करें",
    upload: "फोटो अपलोड करें",
    retry: "फिर से स्कैन करें",
    diagnosisLabel: "निदान",
    severity: "गंभीरता",
    precautionsTitle: "सावधानियां",
    weatherTitle: "छिड़काव की स्थिति",
    weatherPending: "छिड़काव की स्थिति जानने के लिए अपना स्थान साझा करें।",
    pesticidesTitle: "सुझाया गया उपचार",
    organic: "जैविक विकल्प",
    chemical: "रासायनिक विकल्प",
    shopsTitle: "नज़दीकी दुकानें",
    shopsPending: "नज़दीकी दुकानें खोजने के लिए अपना स्थान साझा करें।",
    footerTag: "हर फसल की पूरी देखभाल।",
    noImage: "कोई तस्वीर नहीं मिली। कैमरे को पत्ते की ओर करें और फिर कोशिश करें।",
    notLeaf: "यह पत्ता नहीं लग रहा है। कृपया एक साफ़ फोटो लें।",
    scanning: "पत्ता पढ़ा जा रहा है…",
    healthyMsg: "कोई बीमारी नहीं मिली — यह पत्ता स्वस्थ लग रहा है।",
  },
};

let currentLang = "en";

function applyTranslations() {
  const dict = I18N[currentLang];
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) el.textContent = dict[key];
  });
}

document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".lang-btn").forEach((b) => b.classList.remove("is-active"));
    btn.classList.add("is-active");
    currentLang = btn.dataset.lang;
    applyTranslations();
  });
});

applyTranslations();

// ---------------- Camera setup ----------------

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const preview = document.getElementById("captured-preview");
const scanLine = document.getElementById("scan-line");
const statusMessage = document.getElementById("status-message");

const btnCapture = document.getElementById("btn-capture");
const btnRetry = document.getElementById("btn-retry");
const fileInput = document.getElementById("file-input");
const resultsSection = document.getElementById("results");

let stream = null;

async function startCamera() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
    video.srcObject = stream;
  } catch (err) {
    setStatus("Camera unavailable — use 'Upload photo' instead.", true);
  }
}
startCamera();

function setStatus(msg, isError = false) {
  statusMessage.textContent = msg || "";
  statusMessage.classList.toggle("is-info", !isError);
}

function showScanningState(isScanning) {
  scanLine.classList.toggle("is-scanning", isScanning);
}

function resetToScanView() {
  resultsSection.classList.add("hidden");
  preview.classList.add("hidden");
  video.classList.remove("hidden");
  btnRetry.classList.add("hidden");
  btnCapture.classList.remove("hidden");
  setStatus("");
}

btnRetry.addEventListener("click", resetToScanView);

btnCapture.addEventListener("click", () => {
  const ctx = canvas.getContext("2d");
  canvas.width = video.videoWidth || 300;
  canvas.height = video.videoHeight || 300;
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  canvas.toBlob((blob) => submitImage(blob), "image/jpeg", 0.92);

  preview.src = canvas.toDataURL("image/jpeg");
  video.classList.add("hidden");
  preview.classList.remove("hidden");
});

fileInput.addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (!file) return;
  preview.src = URL.createObjectURL(file);
  video.classList.add("hidden");
  preview.classList.remove("hidden");
  submitImage(file);
});

// ---------------- Geolocation ----------------

function getLocation() {
  return new Promise((resolve) => {
    if (!navigator.geolocation) return resolve(null);
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
      () => resolve(null),
      { timeout: 5000 }
    );
  });
}

// ---------------- Submit + render ----------------

async function submitImage(blob) {
  showScanningState(true);
  setStatus(I18N[currentLang].scanning, false);
  resultsSection.classList.add("hidden");
  btnCapture.classList.add("hidden");
  btnRetry.classList.remove("hidden");

  const location = await getLocation();

  const formData = new FormData();
  formData.append("image", blob, "leaf.jpg");
  if (location) {
    formData.append("lat", location.lat);
    formData.append("lon", location.lon);
  }

  try {
    const res = await fetch(`${API_BASE}/api/scan`, { method: "POST", body: formData });
    const data = await res.json();
    handleResponse(data);
  } catch (err) {
    setStatus("Couldn't reach the Sasya360 server. Is the backend running?", true);
  } finally {
    showScanningState(false);
  }
}

function handleResponse(data) {
  const dict = I18N[currentLang];

  if (data.status === "no_image") {
    setStatus(dict.noImage, true);
    return;
  }
  if (data.status === "not_leaf") {
    setStatus(dict.notLeaf, true);
    return;
  }
  if (data.status !== "ok") {
    setStatus("Something went wrong. Please try again.", true);
    return;
  }

  setStatus("");
  resultsSection.classList.remove("hidden");

  const { prediction, severity, details, weather_advisory, nearby_shops } = data;
  const isHealthy = details.category === "healthy";

  // Confidence ring
  const pct = Math.round(prediction.confidence * 100);
  document.getElementById("confidence-value").textContent = `${pct}%`;
  document.getElementById("confidence-ring").style.background =
    `conic-gradient(var(--canopy) ${pct * 3.6}deg, var(--husk-deep) 0deg)`;

  document.getElementById("disease-name").textContent = isHealthy
    ? dict.healthyMsg
    : details.display_name;
  document.getElementById("disease-description").textContent = details.description;
  document.getElementById("treatment-text").textContent = details.treatment;

  // Severity
  document.getElementById("severity-label").textContent = severity.severity_label;
  document.getElementById("severity-fill").style.width = `${severity.severity_pct}%`;

  // Pesticides
  const organicList = document.getElementById("pesticide-organic");
  const chemicalList = document.getElementById("pesticide-chemical");
  organicList.innerHTML = "";
  chemicalList.innerHTML = "";
  (details.pesticides.organic || []).forEach((p) => organicList.appendChild(pesticideItem(p)));
  (details.pesticides.chemical || []).forEach((p) => chemicalList.appendChild(pesticideItem(p)));

  document.getElementById("safety-note").textContent = details.safety_note || "";

  // Weather
  const weatherText = document.getElementById("weather-text");
  if (weather_advisory && weather_advisory.reason) {
    weatherText.textContent = weather_advisory.reason;
  } else {
    weatherText.textContent = dict.weatherPending;
  }

  // Shops
  const shopsList = document.getElementById("shops-list");
  shopsList.innerHTML = "";
  if (nearby_shops && nearby_shops.length) {
    nearby_shops.forEach((shop) => {
      const li = document.createElement("li");
      li.innerHTML = `
        <div>
          <span class="shop-name">${shop.name}</span><br/>
          <span class="shop-address">${shop.address || ""}</span>
        </div>
        ${shop.rating ? `<span>★ ${shop.rating}</span>` : ""}
      `;
      shopsList.appendChild(li);
    });
  } else {
    const li = document.createElement("li");
    li.className = "shops-empty";
    li.textContent = dict.shopsPending;
    shopsList.appendChild(li);
  }
}

function pesticideItem(p) {
  const li = document.createElement("li");
  li.innerHTML = `<span class="pest-name">${p.name}</span><span class="pest-note">${p.note || ""}</span>`;
  return li;
}
