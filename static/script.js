
"use strict";

// ==========================================
// AGRISENSE AI - FINAL FRONTEND CONTROLLER
// ==========================================

const $ = id => document.getElementById(id);

let language = "en";
let dashboardData = null;
let forecastData = null;
let historyData = [];
let formInitialized = false;
let dashboardBusy = false;
let analysisBusy = false;
let leafBusy = false;
let previewURL = null;
let forecastRequest = 0;

// ==========================================
// TAMIL TRANSLATION
// ==========================================

const tamil = {
    overview: "முகப்பு",
    soil: "மண் வள ஆய்வு",
    fertilizer: "உரப் பரிந்துரைகள்",
    leaf: "தாவர நோய் கண்டறிதல்",
    prediction: "முன்கணிப்பு",
    history: "முந்தைய பதிவுகள்",
    workspace: "வேளாண்மை மேலாண்மை",
    dashboard: "வயல் கண்காணிப்பு",
    heroTitle: "அறிவார்ந்த விவசாயம். சிறந்த மகசூல்.",
    heroText: "நேரடி வயல் கண்காணிப்பு மற்றும் செயற்கை நுண்ணறிவு வழிகாட்டுதல்.",
    liveSensors: "நேரடி வயல் நிலவரம்",
    temperature: "காற்று வெப்பநிலை",
    humidity: "காற்று ஈரப்பதம்",
    moisture: "மண் ஈரப்பதம்",
    soilTemperature: "மண் வெப்பநிலை",
    alerts: "எச்சரிக்கைகள்",
    soilDescription: "மண் பரிசோதனை மதிப்புகளை உள்ளிடவும்.",
    nitrogen: "தழைச்சத்து (N)",
    phosphorus: "மணிச்சத்து (P)",
    potassium: "சாம்பல் சத்து (K)",
    rainfall: "மழையளவு (மி.மீ)",
    crop: "பயிரைத் தேர்ந்தெடுக்கவும்",
    soilType: "மண் வகை",
    soilNote: "மண் பரிசோதனை மதிப்புகளை சரியான அலகுகளில் உள்ளிடவும். இவை சோதனை வரம்புகள்.",
    save: "மண் தரவைச் சேமி",
    analyze: "AI ஆய்வு செய்",
    assessment: "மண் வள மதிப்பீடு",
    natural: "இயற்கை உரங்கள்",
    chemical: "ரசாயன உரங்கள்",
    cropRecommendation: "பயிர் பரிந்துரைகள்",
    cropNote: "AI மதிப்பெண்கள் பயிரின் பொருத்தத்தை உறுதி செய்வதில்லை.",
    upload: "இலை படத்தைப் பதிவேற்றவும்",
    scan: "இலையை ஆய்வு செய்",
    detection: "நோய் கண்டறிதல் முடிவு",
    naturalTreatment: "இயற்கை நோய் மேலாண்மை",
    chemicalTreatment: "ரசாயன நோய் மேலாண்மை",
    prevention: "தடுப்பு நடவடிக்கைகள்",
    leafNote: "சிகிச்சைக்கு முன் AI முடிவை சரிபார்க்கவும்.",
    forecastDescription: "வயல் நிலவர முன்கணிப்பு",
    moistureForecast: "மண் ஈரப்பத முன்கணிப்பு",
    irrigation: "நீர்ப்பாசன எச்சரிக்கை",
    risk: "சுற்றுச்சூழல் நோய் அபாயம்",
    liveField: "நேரடி வயல் தரவு",
    demo: "மாதிரி சோதனை தரவு",
    forecastNote: "வானிலை மற்றும் நீர்ப்பாசன மாற்றங்களால் முன்கணிப்புகள் மாறலாம்.",
    refresh: "புதுப்பிக்கவும்",
    systemStatus: "அமைப்பு தகவல்கள்",
    sensorRecords: "சென்சார் பதிவுகள்",
    analysisRecords: "AI ஆய்வு பதிவுகள்",
    leafRecords: "இலை ஆய்வு பதிவுகள்"
};

const dictionary = {
    "Online": "இணைப்பில் உள்ளது",
    "Offline": "இணைப்பு இல்லை",
    "LOW": "குறைவு",
    "NORMAL": "இயல்பு",
    "HIGH": "அதிகம்",
    "Nitrogen": "தழைச்சத்து",
    "Phosphorus": "மணிச்சத்து",
    "Potassium": "சாம்பல் சத்து",
    "Increasing": "அதிகரிக்கிறது",
    "Decreasing": "குறைகிறது",
    "Stable": "நிலையானது",
    "Attention Required": "கவனம் தேவை",
    "No Immediate Alerts": "உடனடி எச்சரிக்கை இல்லை",
    "Tomato": "தக்காளி",
    "Potato": "உருளைக்கிழங்கு",
    "Bell Pepper": "குடைமிளகாய்",
    "Paddy": "நெல்",
    "Rice": "நெல்",
    "Maize": "மக்காச்சோளம்",
    "Wheat": "கோதுமை",
    "Cotton": "பருத்தி",
    "Sugarcane": "கரும்பு",
    "Ground Nuts": "நிலக்கடலை",
    "Millets": "சிறுதானியங்கள்",
    "Pulses": "பருப்பு வகைகள்",
    "Banana": "வாழை",
    "Mango": "மாம்பழம்",
    "Coconut": "தென்னை",
    "Barley": "பார்லி",
    "Oil seeds": "எண்ணெய் வித்துகள்",
    "Tobacco": "புகையிலை",
    "Coffee": "காபி",
    "Pomegranate": "மாதுளை",
    "Loamy": "கலவை மண்",
    "Black": "கரிசல் மண்",
    "Clayey": "களிமண்",
    "Red": "செம்மண்",
    "Sandy": "மணற்பாங்கான மண்",
    "Vermicompost": "மண்புழு உரம்",
    "Well-decomposed farmyard manure": "நன்கு மக்கிய தொழு உரம்",
    "Green manure": "பசுந்தாள் உரம்",
    "Neem cake": "வேப்பம் புண்ணாக்கு",
    "Bone meal": "எலும்புத்தூள்",
    "Rock phosphate where soil conditions suit": "மண்ணுக்கு ஏற்ற பாறை பாஸ்பேட்",
    "Phosphorus-enriched compost": "மணிச்சத்து செறிவூட்டப்பட்ட உரம்",
    "Urea": "யூரியா",
    "Ammonium sulphate": "அம்மோனியம் சல்பேட்",
    "Single Super Phosphate (SSP)": "சிங்கிள் சூப்பர் பாஸ்பேட்",
    "Diammonium Phosphate (DAP)": "டை அம்மோனியம் பாஸ்பேட்",
    "Healthy": "ஆரோக்கியமான இலை",
    "Early Blight": "ஆரம்ப இலைக்கருகல் நோய்",
    "Late Blight": "பிந்தைய இலைக்கருகல் நோய்",
    "Bacterial Spot": "பாக்டீரியா இலைப்புள்ளி நோய்",
    "Leaf Mold": "இலை பூஞ்சை நோய்",
    "Septoria Leaf Spot": "செப்டோரியா இலைப்புள்ளி நோய்",
    "Target Spot": "வட்ட இலைப்புள்ளி நோய்",
    "Mosaic Virus": "மொசைக் வைரஸ்",
    "Yellow Leaf Curl Virus": "மஞ்சள் இலைச்சுருள் வைரஸ்",
    "Spider Mites": "சிலந்திப் பூச்சிகள்",
    "Possible Disease": "நோய் இருக்க வாய்ப்புள்ளது",
    "Likely Healthy": "ஆரோக்கியமாக இருக்க வாய்ப்புள்ளது",
    "Uncertain": "உறுதியற்ற முடிவு",
    "Fungal infection": "பூஞ்சைத் தொற்று",
    "Remove affected lower leaves": "பாதிக்கப்பட்ட கீழ் இலைகளை அகற்றவும்",
    "Avoid overhead irrigation": "இலைகளின் மீது நீர் பாய்ச்சுவதைத் தவிர்க்கவும்",
    "Maintain proper plant spacing": "சரியான பயிர் இடைவெளியைப் பராமரிக்கவும்",
    "Practice crop rotation": "பயிர் சுழற்சி முறையைப் பின்பற்றவும்",
    "Avoid prolonged leaf wetness": "இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதைத் தவிர்க்கவும்",
    "Low indicator-based risk": "குறைந்த சுற்றுச்சூழல் அபாயம்",
    "Moderate environmental risk": "மிதமான சுற்றுச்சூழல் அபாயம்",
    "High environmental risk": "அதிக சுற்றுச்சூழல் அபாயம்",
    "unsupported_crop": "இந்த பயிருக்கு ML மாதிரி ஆதரவு இல்லை"
};

// ==========================================
// GENERAL HELPERS
// ==========================================

function bilingual(en, ta) {
    return language === "ta" ? ta : en;
}

function tr(value) {
    const text = String(value ?? "—");

    if (language !== "ta") {
        return text;
    }

    const key = Object.keys(dictionary).find(
        item => item.toLowerCase() === text.toLowerCase()
    );

    return key ? dictionary[key] : text;
}

function setText(id, value) {
    const element = $(id);

    if (element) {
        element.textContent = value ?? "—";
    }
}

function setHTML(id, value) {
    const element = $(id);

    if (element) {
        element.innerHTML = value;
    }
}

function esc(value) {
    return String(value ?? "—").replace(
        /[&<>"']/g,
        char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[char]
    );
}

function formatValue(value) {
    if (value === null || value === undefined || value === "") {
        return "--";
    }

    const number = Number(value);

    return Number.isFinite(number)
        ? Number(number.toFixed(2))
        : "--";
}

function formatDate(value) {
    if (!value) {
        return "—";
    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "—";
    }

    return date.toLocaleString(
        language === "ta" ? "ta-IN" : "en-IN"
    );
}

function setStatus(id, value) {
    const element = $(id);

    if (!element) {
        return;
    }

    element.textContent = tr(value);

    element.className = "status " +
        (value === "Online" ? "online" : "offline");
}

function showMessage(id, message, error = false) {
    const element = $(id);

    if (!element) {
        return;
    }

    element.textContent = message;

    element.className = "message " +
        (error ? "danger" : "good");
}

function listHTML(items) {
    if (!Array.isArray(items) || items.length === 0) {
        return bilingual(
            "No recommendations available.",
            "பரிந்துரைகள் இல்லை."
        );
    }

    return "<ul>" + items.map(item => {
        const text = typeof item === "object"
            ? JSON.stringify(item)
            : tr(item);

        return `<li>${esc(text)}</li>`;
    }).join("") + "</ul>";
}

// ==========================================
// LANGUAGE SELECTION
// ==========================================

function selectLanguage(lang) {
    language = lang === "ta" ? "ta" : "en";

    try {
        localStorage.setItem("agriLanguage", language);
    } catch (error) {
        console.warn("Language storage unavailable");
    }

    document.documentElement.lang = language;

    if ($("language")) {
        $("language").value = language;
    }

    if ($("welcome")) {
        $("welcome").hidden = true;
    }

    document.querySelectorAll("[data-t]").forEach(element => {
        if (!element.dataset.english) {
            element.dataset.english =
                element.textContent.trim();
        }

        element.textContent = language === "ta"
            ? tamil[element.dataset.t] ||
              element.dataset.english
            : element.dataset.english;
    });

    ["crop", "soil_type"].forEach(id => {
        const select = $(id);

        if (!select) {
            return;
        }

        Array.from(select.options).forEach(option => {
            option.textContent = tr(option.value);
        });
    });

    if (dashboardData) {
        renderDashboard(dashboardData);
    }

    if (forecastData) {
        renderForecast(forecastData);
    }

    renderHistory(historyData);
}

// ==========================================
// FLASK REST API
// ==========================================

async function api(url, options = {}) {
    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 120000);

    try {
        const response = await fetch(url, {
            cache: "no-store",
            ...options,
            signal: controller.signal
        });

        let data;

        try {
            data = await response.json();
        } catch (error) {
            throw new Error("Invalid server response");
        }

        if (!response.ok || data.success === false) {
            let message = data.error ||
                data.message ||
                "Request failed";

            if (Array.isArray(data.missing)) {
                message += ": " + data.missing.join(", ");
            }

            throw new Error(message);
        }

        return data;

    } finally {
        clearTimeout(timeout);
    }
}

function postJSON(url, data) {
    return api(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });
}

// ==========================================
// LIVE SENSOR DASHBOARD
// ==========================================

async function loadDashboard() {
    if (dashboardBusy) {
        return;
    }

    dashboardBusy = true;

    try {
        dashboardData = await api("/api/dashboard");

        renderDashboard(dashboardData);

    } catch (error) {
        setStatus("serverStatus", "Offline");
        setStatus("sensorStatus", "Offline");

        setText(
            "lastUpdate",
            bilingual(
                "Server connection unavailable",
                "சேவையக இணைப்பு இல்லை"
            )
        );

        document.querySelectorAll(".sensor-card")
            .forEach(card => card.classList.add("stale"));

        console.error(error);

    } finally {
        dashboardBusy = false;
    }
}

function renderDashboard(data) {
    setStatus(
        "serverStatus",
        data.server_status || "Online"
    );

    setStatus(
        "sensorStatus",
        data.sensor_status || "Offline"
    );

    const sensors = data.sensor_data || {};

    const online = data.sensor_status === "Online";

    [
        "temperature",
        "humidity",
        "moisture",
        "soil_temperature"
    ].forEach(key => {
        setText(key, formatValue(sensors[key]));
    });

    document.querySelectorAll(".sensor-card")
        .forEach(card => {
            card.classList.toggle("stale", !online);
        });

    if (data.last_sensor_update) {
        setText(
            "lastUpdate",
            bilingual("Last received: ", "கடைசி பதிவு: ") +
            formatDate(data.last_sensor_update) +
            (!online
                ? bilingual(" — Stale data", " — பழைய தரவு")
                : "")
        );
    } else {
        setText(
            "lastUpdate",
            bilingual(
                "Waiting for sensor data",
                "சென்சார் தரவுக்காக காத்திருக்கிறது"
            )
        );
    }

    // Restore saved values without interrupting editing.

    if (!formInitialized) {
        [
            "N",
            "P",
            "K",
            "ph",
            "ec",
            "rainfall",
            "crop",
            "soil_type"
        ].forEach(key => {
            const element = $(key);

            if (
                element &&
                sensors[key] !== null &&
                sensors[key] !== undefined
            ) {
                element.value = sensors[key];
            }
        });

        formInitialized = true;
    }

    if (!analysisBusy) {
        if (data.soil_analysis) {
            renderSoil(data.soil_analysis);
        } else {
            clearSoil();
        }
    }

    if (!leafBusy) {
        if (data.leaf_analysis) {
            renderLeaf(data.leaf_analysis);
        } else {
            clearLeaf();
        }
    }

    const database = data.database || {};

    setText(
        "sensorCount",
        database.sensor_readings ?? 0
    );

    setText(
        "analysisCount",
        database.analysis_reports ?? 0
    );

    setText(
        "leafCount",
        database.leaf_records ?? 0
    );
}

// ==========================================
// MANUAL SOIL DATA
// ==========================================

function readSoilForm() {
    const data = {};

    [
        "N",
        "P",
        "K",
        "ph",
        "ec",
        "rainfall"
    ].forEach(key => {
        const element = $(key);

        if (!element) {
            throw new Error("Missing input: " + key);
        }

        const raw = element.value.trim();

        if (raw === "") {
            throw new Error("Enter " + key);
        }

        const value = Number(raw);

        if (!Number.isFinite(value)) {
            throw new Error("Invalid value: " + key);
        }

        data[key] = value;
    });

    data.crop = $("crop").value;
    data.soil_type = $("soil_type").value;

    return data;
}

async function saveManual() {
    const form = $("soilForm");

    if (!form || !form.reportValidity()) {
        throw new Error(
            bilingual(
                "Complete all soil inputs",
                "அனைத்து மண் மதிப்புகளையும் உள்ளிடவும்"
            )
        );
    }

    const result = await postJSON(
        "/api/manual",
        readSoilForm()
    );

    showMessage(
        "soilMessage",
        bilingual(
            "Soil data saved successfully",
            "மண் தரவு சேமிக்கப்பட்டது"
        )
    );

    return result;
}

async function handleSoilSubmit(event) {
    event.preventDefault();

    const button = event.target.querySelector(
        'button[type="submit"]'
    );

    if (button) {
        button.disabled = true;
    }

    try {
        await saveManual();
        await loadDashboard();
        await checkTFT();

    } catch (error) {
        showMessage(
            "soilMessage",
            error.message,
            true
        );

    } finally {
        if (button) {
            button.disabled = false;
        }
    }
}

// ==========================================
// SOIL AI ANALYSIS
// ==========================================

async function analyzeSoil() {
    if (analysisBusy) {
        return;
    }

    analysisBusy = true;

    const button = $("analyzeButton");

    if (button) {
        button.disabled = true;
    }

    try {
        await saveManual();

        showMessage(
            "soilMessage",
            bilingual(
                "Analyzing soil conditions...",
                "மண் வளம் ஆய்வு செய்யப்படுகிறது..."
            )
        );

        const result = await api("/api/analyze", {
            method: "POST"
        });

        renderSoil(result.report);

        if (dashboardData) {
            dashboardData.soil_analysis = result.report;
        }

        showMessage(
            "soilMessage",
            bilingual(
                "AI analysis completed",
                "AI ஆய்வு முடிந்தது"
            )
        );

    } catch (error) {
        showMessage(
            "soilMessage",
            error.message,
            true
        );

    } finally {
        analysisBusy = false;

        if (button) {
            button.disabled = false;
        }

        await loadDashboard();
        await checkTFT();
    }
}

function clearSoil() {
    setHTML(
        "nutrientResults",
        ["N", "P", "K"].map(key =>
            `<div class="panel">${key} —</div>`
        ).join("")
    );

    [
        "alerts",
        "soilAssessment",
        "naturalResults",
        "chemicalResults",
        "cropResults"
    ].forEach(id => {
        setText(
            id,
            bilingual(
                "Run soil analysis first.",
                "மண் ஆய்வு செய்யவும்."
            )
        );
    });

    setText("analysisTime", "");
    setText("fertilizerModel", "");
}

function renderSoil(report) {
    if (!report || !report.soil_intelligence) {
        return;
    }

    const soil = report.soil_intelligence;
    const assessment = soil.soil_analysis || {};
    const nutrients = assessment.nutrients || {};

    setText(
        "analysisTime",
        bilingual("Analysis time: ", "ஆய்வு நேரம்: ") +
        formatDate(report.timestamp) +
        " | " +
        bilingual("Sensor reference: ", "சென்சார் பதிவு: ") +
        formatDate(report.sensor_reference_time)
    );

    const cards = Object.entries(nutrients)
        .map(([key, item]) => {
            const color = item.status === "NORMAL"
                ? "good"
                : "warning";

            return `
                <div class="panel">
                    <small>
                        ${esc(tr(item.name || key))}
                        (${esc(key)})
                    </small>

                    <div class="nutrient-value">
                        ${esc(formatValue(item.value))}
                    </div>

                    <strong class="${color}">
                        ${esc(tr(item.status))}
                    </strong>

                    <p class="note">
                        ${bilingual("Demo range", "சோதனை வரம்பு")}:
                        ${esc(item.reference_min)}
                        –
                        ${esc(item.reference_max)}
                    </p>
                </div>
            `;
        }).join("");

    setHTML("nutrientResults", cards);

    setHTML(
        "alerts",
        `<strong>${esc(tr(report.overall_status))}</strong>` +
        (
            report.alerts && report.alerts.length
                ? listHTML(report.alerts)
                : ""
        )
    );

    const ph = assessment.ph || {};
    const ec = assessment.ec || {};

    setHTML(
        "soilAssessment",
        `
        <p>
            <strong>pH:</strong>
            ${esc(formatValue(ph.value))}
            — ${esc(tr(ph.status))}
        </p>

        <p>
            <strong>EC:</strong>
            ${esc(formatValue(ec.value))} dS/m
            — ${esc(tr(ec.status))}
        </p>

        ${listHTML(assessment.recommendations)}

        <p class="note">
            ${esc(assessment.disclaimer || "")}
        </p>
        `
    );

    const natural = soil.priority_1 || {};
    const chemical = soil.priority_2 || {};

    setHTML(
        "naturalResults",
        listHTML(natural.recommendations)
    );

    setHTML(
        "chemicalResults",
        listHTML(chemical.possible_options)
    );

    const model =
        chemical.experimental_ml_prediction || {};

    setText(
        "fertilizerModel",
        model.fertilizer
            ? bilingual(
                "Experimental ML suggestion: ",
                "சோதனை AI பரிந்துரை: "
              ) + tr(model.fertilizer)
            : "ML: " + tr(model.status || "Unavailable")
    );

    const crops = soil.crop_recommendations || [];

    if (!crops.length) {
        setText(
            "cropResults",
            bilingual(
                "No crop recommendations available.",
                "பயிர் பரிந்துரைகள் இல்லை."
            )
        );

        return;
    }

    const cropCards = crops.map(item => {
        const score = Math.max(
            0,
            Math.min(
                100,
                Number(item.model_score) || 0
            )
        );

        return `
            <strong>${esc(tr(item.crop))}</strong>

            <small>
                — ${score.toFixed(1)}% model score
            </small>

            <div class="score-bar">
                <div class="score-fill"
                     style="width:${score}%">
                </div>
            </div>
        `;
    }).join("");

    setHTML("cropResults", cropCards);
}

// ==========================================
// LEAF IMAGE PREVIEW
// ==========================================

function handleImagePreview(event) {
    const file = event.target.files[0];
    const preview = $("imagePreview");

    if (!preview) {
        return;
    }

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    if (!file) {
        preview.hidden = true;
        return;
    }

    previewURL = URL.createObjectURL(file);

    preview.src = previewURL;
    preview.hidden = false;
}

// ==========================================
// LEAF DISEASE AI
// ==========================================

async function handleLeafSubmit(event) {
    event.preventDefault();

    if (leafBusy) {
        return;
    }

    const file = $("leafImage").files[0];

    if (!file) {
        showMessage(
            "leafMessage",
            "Select a leaf image first",
            true
        );

        return;
    }

    if (file.size > 9.5 * 1024 * 1024) {
        showMessage(
            "leafMessage",
            "Image exceeds 9.5 MB",
            true
        );

        return;
    }

    leafBusy = true;

    const button = event.target.querySelector(
        'button[type="submit"]'
    );

    if (button) {
        button.disabled = true;
    }

    try {
        showMessage(
            "leafMessage",
            bilingual(
                "Analyzing leaf image...",
                "இலை ஆய்வு செய்யப்படுகிறது..."
            )
        );

        await postJSON("/api/manual", {
            crop: $("crop").value,
            soil_type: $("soil_type").value
        });

        const formData = new FormData();

        formData.append("image", file);

        const result = await api("/api/leaf", {
            method: "POST",
            body: formData
        });

        renderLeaf(result);

        if (dashboardData) {
            dashboardData.leaf_analysis = result;
        }

        showMessage(
            "leafMessage",
            bilingual(
                "Leaf analysis completed",
                "இலை ஆய்வு முடிந்தது"
            )
        );

    } catch (error) {
        showMessage(
            "leafMessage",
            error.message,
            true
        );

    } finally {
        leafBusy = false;

        if (button) {
            button.disabled = false;
        }

        await loadDashboard();
        await checkTFT();
    }
}

function clearLeaf() {
    setText(
        "leafResult",
        bilingual(
            "Upload a leaf image to begin.",
            "இலை படத்தைப் பதிவேற்றவும்."
        )
    );

    setText("naturalTreatment", "—");
    setText("chemicalTreatment", "—");
    setText("prevention", "—");
}

function renderLeaf(data) {
    if (!data || !data.prediction) {
        return;
    }

    const prediction = data.prediction;
    const treatment = data.treatment || {};

    const predictions =
        prediction.top_predictions || [];

    const topResults = predictions.map(item =>
        tr(item.crop) +
        " — " +
        tr(item.disease) +
        " — " +
        formatValue(item.confidence) +
        "%"
    );

    setHTML(
        "leafResult",
        `
        <small>
            ${esc(tr(prediction.crop))}
        </small>

        <h2>
            ${esc(tr(prediction.disease))}
        </h2>

        <div class="nutrient-value">
            ${esc(formatValue(prediction.confidence))}%
        </div>

        <small>
            ${bilingual(
                "Model confidence",
                "AI மாதிரி நம்பிக்கை"
            )}
        </small>

        <p class="warning">
            ${esc(tr(prediction.status))}
        </p>

        <p>
            ${esc(tr(treatment.cause || ""))}
        </p>

        <strong>
            ${bilingual(
                "Top predictions",
                "முக்கிய முன்கணிப்புகள்"
            )}
        </strong>

        ${listHTML(topResults)}
        `
    );

    if (treatment.success) {
        setHTML(
            "naturalTreatment",
            listHTML(
                treatment.priority_1?.recommendations
            )
        );

        setHTML(
            "chemicalTreatment",
            listHTML(
                treatment.priority_2?.recommendations
            )
        );

        setHTML(
            "prevention",
            listHTML(treatment.prevention)
        );

    } else {
        setText(
            "naturalTreatment",
            treatment.message ||
            "Treatment unavailable"
        );

        setText(
            "chemicalTreatment",
            bilingual(
                "Verify the leaf prediction first.",
                "நோய் கண்டறிதலை முதலில் சரிபார்க்கவும்."
            )
        );

        setText("prevention", "—");
    }
}

// ==========================================
// OFFLINE CHART ENGINE
// ==========================================

function drawChart(id, points, threshold = null) {
    const canvas = $(id);

    if (!canvas) {
        return;
    }

    const width = Math.max(
        canvas.clientWidth,
        250
    );

    const height = 260;
    const ratio = window.devicePixelRatio || 1;

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    const ctx = canvas.getContext("2d");

    if (!ctx) {
        return;
    }

    ctx.scale(ratio, ratio);
    ctx.clearRect(0, 0, width, height);

    const valid = points.filter(item =>
        item.value !== null &&
        item.value !== undefined &&
        Number.isFinite(Number(item.value)) &&
        Number.isFinite(Number(item.time))
    ).sort((a, b) => a.time - b.time);

    if (!valid.length) {
        ctx.fillStyle = "#778578";
        ctx.font = "14px Segoe UI";

        ctx.fillText(
            bilingual(
                "Not enough data available",
                "போதுமான தரவு இல்லை"
            ),
            20,
            50
        );

        return;
    }

    const left = 45;
    const right = width - 28;
    const top = 20;
    const bottom = height - 38;

    const minTime = valid[0].time;
    const maxTime = valid[valid.length - 1].time;

    const timeRange = Math.max(
        maxTime - minTime,
        1
    );

    const x = time => {
        if (valid.length === 1) {
            return (left + right) / 2;
        }

        return left +
            (time - minTime) /
            timeRange *
            (right - left);
    };

    const y = value => bottom -
        Math.max(
            0,
            Math.min(100, Number(value))
        ) / 100 * (bottom - top);

    ctx.font = "11px Segoe UI";

    // Horizontal grid lines

    for (let value = 0; value <= 100; value += 25) {
        ctx.strokeStyle = "#e3eae0";
        ctx.lineWidth = 1;

        ctx.beginPath();
        ctx.moveTo(left, y(value));
        ctx.lineTo(right, y(value));
        ctx.stroke();

        ctx.fillStyle = "#778578";

        ctx.fillText(
            value + "%",
            3,
            y(value) + 4
        );
    }

    // Irrigation threshold

    if (
        threshold !== null &&
        Number.isFinite(Number(threshold))
    ) {
        ctx.strokeStyle = "#c28a43";
        ctx.setLineDash([6, 5]);

        ctx.beginPath();
        ctx.moveTo(left, y(threshold));
        ctx.lineTo(right, y(threshold));
        ctx.stroke();

        ctx.setLineDash([]);

        ctx.fillStyle = "#b77b32";

        ctx.fillText(
            threshold + "%",
            right - 30,
            y(threshold) - 7
        );
    }

    // Moisture trend line

    ctx.strokeStyle = "#4d8858";
    ctx.lineWidth = 3;

    ctx.beginPath();

    valid.forEach((item, index) => {
        if (index === 0) {
            ctx.moveTo(
                x(item.time),
                y(item.value)
            );
        } else {
            ctx.lineTo(
                x(item.time),
                y(item.value)
            );
        }
    });

    ctx.stroke();

    // Data points

    const interval = Math.max(
        1,
        Math.ceil(valid.length / 5)
    );

    valid.forEach((item, index) => {
        ctx.fillStyle = "#4d8858";

        ctx.beginPath();

        ctx.arc(
            x(item.time),
            y(item.value),
            3.5,
            0,
            Math.PI * 2
        );

        ctx.fill();

        if (
            index % interval === 0 ||
            index === valid.length - 1
        ) {
            ctx.fillStyle = "#778578";
            ctx.textAlign = "center";

            ctx.fillText(
                item.label || "",
                x(item.time),
                bottom + 20
            );
        }
    });

    ctx.textAlign = "left";
}

// ==========================================
// PREDICTIVE INTELLIGENCE
// ==========================================

async function loadForecast() {
    const requestId = ++forecastRequest;

    const demo = $("forecastMode")?.value === "demo";

    setText(
        "forecastLabel",
        bilingual(
            "Loading forecast...",
            "முன்கணிப்பு பெறப்படுகிறது..."
        )
    );

    try {
        const result = await api(
            "/api/predict" +
            (demo ? "?demo=1" : "")
        );

        if (requestId !== forecastRequest) {
            return;
        }

        forecastData = result;

        renderForecast(result);

    } catch (error) {
        if (requestId !== forecastRequest) {
            return;
        }

        forecastData = null;

        setText("forecastLabel", error.message);
        setHTML("forecastTable", "");
        setText("irrigationResult", "Unavailable");
        setText("riskResult", "Unavailable");

        drawChart("forecastChart", []);
    }
}

function renderForecast(data) {
    const report = data.forecast || {};

    setText(
        "forecastLabel",
        data.simulated_data
            ? bilingual(
                "SIMULATED DEMO — Not actual field data",
                "மாதிரி சோதனை — உண்மையான வயல் தரவு அல்ல"
              )
            : bilingual(
                "Live field forecast",
                "நேரடி வயல் முன்கணிப்பு"
              )
    );

    const moisture = report.soil_moisture || {};

    const points = [];

    if (moisture.status === "success") {
        points.push({
            time: new Date(
                moisture.last_reading_time
            ).getTime(),

            value: moisture.current_value,

            label: bilingual("Current", "தற்போது")
        });

        (moisture.forecast || []).forEach(item => {
            points.push({
                time: new Date(
                    item.timestamp
                ).getTime(),

                value: item.predicted_value,

                label: "+" + item.after_hours + "h"
            });
        });
    }

    drawChart(
        "forecastChart",
        points,
        report.irrigation?.threshold ?? 30
    );

    const parameters = [
        [
            bilingual("Soil Moisture", "மண் ஈரப்பதம்"),
            "soil_moisture",
            "%"
        ],
        [
            bilingual("Air Temperature", "காற்று வெப்பநிலை"),
            "air_temperature",
            "°C"
        ],
        [
            bilingual("Humidity", "காற்று ஈரப்பதம்"),
            "humidity",
            "%"
        ],
        [
            bilingual("Soil Temperature", "மண் வெப்பநிலை"),
            "soil_temperature",
            "°C"
        ]
    ];

    const rows = parameters.map(
        ([name, key, unit]) => {
            const result = report[key] || {};

            const values = result.forecast || [];

            function future(hour) {
                const item = values.find(
                    value => value.after_hours === hour
                );

                return item
                    ? formatValue(item.predicted_value) + unit
                    : "--";
            }

            const current =
                result.current_value == null
                    ? "--"
                    : formatValue(result.current_value) + unit;

            return `
                <tr>
                    <td>${esc(name)}</td>
                    <td>${esc(current)}</td>
                    <td>${esc(future(1))}</td>
                    <td>${esc(future(3))}</td>
                    <td>${esc(future(6))}</td>
                    <td>
                        ${esc(tr(
                            result.trend || "Unavailable"
                        ))}
                    </td>
                </tr>
            `;
        }
    ).join("");

    setHTML(
        "forecastTable",
        `
        <table>
            <thead>
                <tr>
                    <th>Parameter</th>
                    <th>Current</th>
                    <th>+1 Hour</th>
                    <th>+3 Hours</th>
                    <th>+6 Hours</th>
                    <th>Trend</th>
                </tr>
            </thead>

            <tbody>${rows}</tbody>
        </table>
        `
    );

    const irrigation = report.irrigation || {};

    const warning =
        irrigation.status === "early_warning" ||
        irrigation.status === "check_irrigation_now";

    let irrigationHTML = `
        <strong class="${warning ? "warning" : ""}">
            ${esc(
                irrigation.message ||
                "Insufficient historical data"
            )}
        </strong>
    `;

    if (irrigation.estimated_threshold_time) {
        irrigationHTML += `
            <p>
                Estimated threshold time:
                ${esc(formatDate(
                    irrigation.estimated_threshold_time
                ))}
            </p>
        `;
    }

    setHTML(
        "irrigationResult",
        irrigationHTML
    );

    const risk = report.environmental_risk || {};

    setHTML(
        "riskResult",
        `
        <strong>
            ${esc(tr(risk.risk || "Unknown"))}
        </strong>

        ${risk.alerts?.length
            ? listHTML(risk.alerts)
            : ""}

        <p class="note">
            ${esc(risk.disclaimer || "")}
        </p>
        `
    );
}

// ==========================================
// HISTORICAL DATA
// ==========================================

async function loadHistory() {
    try {
        const result = await api(
            "/api/history?limit=100"
        );

        historyData = Array.isArray(result.records)
            ? result.records
            : [];

        renderHistory(historyData);

    } catch (error) {
        historyData = [];

        setText("historyTable", error.message);

        drawChart("historyChart", []);
    }
}

function renderHistory(records) {
    if (!Array.isArray(records)) {
        records = [];
    }

    const points = records.map(record => {
        const date = new Date(record.timestamp);

        return {
            time: date.getTime(),

            value: record.moisture,

            label: date.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit"
            })
        };
    });

    drawChart("historyChart", points);

    if (!records.length) {
        setText(
            "historyTable",
            bilingual(
                "No historical records available.",
                "முந்தைய பதிவுகள் இல்லை."
            )
        );

        return;
    }

    const rows = [...records]
        .reverse()
        .map(record => `
            <tr>
                <td>
                    ${esc(formatDate(record.timestamp))}
                </td>

                <td>
                    ${esc(formatValue(record.temperature))}
                </td>

                <td>
                    ${esc(formatValue(record.humidity))}
                </td>

                <td>
                    ${esc(formatValue(record.moisture))}
                </td>

                <td>
                    ${esc(formatValue(record.soil_temperature))}
                </td>

                <td>
                    ${esc(formatValue(record.nitrogen))}
                </td>

                <td>
                    ${esc(formatValue(record.phosphorus))}
                </td>

                <td>
                    ${esc(formatValue(record.potassium))}
                </td>

                <td>
                    ${esc(formatValue(record.ph))}
                </td>

                <td>
                    ${esc(formatValue(record.ec))}
                </td>
            </tr>
        `).join("");

    setHTML(
        "historyTable",
        `
        <table>
            <thead>
                <tr>
                    <th>Time</th>
                    <th>Air Temp °C</th>
                    <th>Humidity %</th>
                    <th>Moisture %</th>
                    <th>Soil Temp °C</th>
                    <th>N</th>
                    <th>P</th>
                    <th>K</th>
                    <th>pH</th>
                    <th>EC</th>
                </tr>
            </thead>

            <tbody>${rows}</tbody>
        </table>
        `
    );
}

// ==========================================
// TFT API STATUS
// ==========================================

async function checkTFT() {
    const element = $("tftStatus");

    if (!element) {
        return;
    }

    try {
        await api("/api/tft");

        element.textContent = bilingual(
            "API Ready",
            "API தயார்"
        );

        element.style.color = "#367d47";

    } catch (error) {
        element.textContent = bilingual(
            "Unavailable",
            "இணைப்பு இல்லை"
        );

        element.style.color = "#b84949";
    }
}

// ==========================================
// SIDEBAR NAVIGATION
// ==========================================

function setupNavigation() {
    document.querySelectorAll(".nav-link")
        .forEach(link => {
            link.addEventListener("click", () => {
                document.querySelectorAll(".nav-link")
                    .forEach(item => {
                        item.classList.remove("active");
                    });

                link.classList.add("active");
            });
        });
}

// ==========================================
// EVENT LISTENERS
// ==========================================

function setupEvents() {
    const soilForm = $("soilForm");
    const leafForm = $("leafForm");
    const leafImage = $("leafImage");

    if (soilForm) {
        soilForm.addEventListener(
            "submit",
            handleSoilSubmit
        );
    }

    if (leafForm) {
        leafForm.addEventListener(
            "submit",
            handleLeafSubmit
        );
    }

    if (leafImage) {
        leafImage.addEventListener(
            "change",
            handleImagePreview
        );
    }

    window.addEventListener("resize", () => {
        if (forecastData) {
            renderForecast(forecastData);
        }

        renderHistory(historyData);
    });

    window.addEventListener("beforeunload", () => {
        if (previewURL) {
            URL.revokeObjectURL(previewURL);
        }
    });
}

// ==========================================
// INITIALIZE AGRISENSE AI
// ==========================================

async function initializeApp() {
    setupEvents();
    setupNavigation();

    let savedLanguage = null;

    try {
        savedLanguage =
            localStorage.getItem("agriLanguage");
    } catch (error) {
        console.warn("Language storage unavailable");
    }

    if (savedLanguage) {
        selectLanguage(savedLanguage);

    } else if ($("welcome")) {
        $("welcome").hidden = false;
    }

    await Promise.allSettled([
        loadDashboard(),
        loadForecast(),
        loadHistory(),
        checkTFT()
    ]);

    // Live sensor refresh

    setInterval(loadDashboard, 3000);

    // Predictive intelligence refresh

    setInterval(loadForecast, 30000);

    // Historical data refresh

    setInterval(loadHistory, 30000);

    // TFT API status refresh

    setInterval(checkTFT, 10000);

    console.log(
        "AgriSense AI Dashboard Initialized Successfully"
    );
}

// ==========================================
// EXPOSE HTML BUTTON FUNCTIONS
// ==========================================

window.selectLanguage = selectLanguage;
window.analyzeSoil = analyzeSoil;
window.loadForecast = loadForecast;
window.loadHistory = loadHistory;

// ==========================================
// START APPLICATION
// ==========================================

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        initializeApp
    );
} else {
    initializeApp();
}

// ==========================================
// END OF AGRISENSE AI
// ==========================================
