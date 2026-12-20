
# ==========================================
# AGRIGUARD+
# SMART AGRICULTURE INTELLIGENCE SYSTEM
# PWA ENABLED BACKEND
# ==========================================

from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    send_from_directory
)

from pathlib import Path
from datetime import datetime
from threading import RLock
from uuid import uuid4

import json
import math

from PIL import Image


# ==========================================
# DATABASE IMPORTS
# ==========================================

from database.db_manager import (
    initialize_database,
    save_sensor_data,
    save_analysis_report,
    save_leaf_record,
    get_latest_reading,
    get_sensor_history,
    get_database_stats
)


# ==========================================
# AI ENGINE IMPORTS
# ==========================================

from engine.agriculture_engine import analyze_agriculture
from engine.leaf_engine import predict_leaf
from engine.disease_management import recommend_treatment
from engine.predictive_engine import generate_forecast


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

TEMPLATE_FOLDER = BASE_DIR / "templates"
STATIC_FOLDER = BASE_DIR / "static"
UPLOAD_FOLDER = BASE_DIR / "uploads"
DATABASE_FOLDER = BASE_DIR / "database"

MANUAL_FILE = DATABASE_FOLDER / "manual_data.json"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
DATABASE_FOLDER.mkdir(parents=True, exist_ok=True)


# ==========================================
# FLASK CONFIGURATION
# ==========================================

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_FOLDER),
    static_folder=str(STATIC_FOLDER),
    static_url_path="/static"
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0

app.json.ensure_ascii = False

LOCK = RLock()

FIELD_ID = "FIELD_01"

PROJECT_NAME = "AgriGuard+"


# ==========================================
# EXPERIMENTAL SOIL REFERENCE LIMITS
# ==========================================

REFERENCE_LIMITS = {
    "N": (40, 80),
    "P": (20, 50),
    "K": (30, 60)
}

SOIL_TYPES = [
    "Black",
    "Clayey",
    "Loamy",
    "Red",
    "Sandy"
]

SENSOR_LIMITS = {
    "temperature": (-40, 85),
    "humidity": (0, 100),
    "moisture": (0, 100),
    "soil_temperature": (-55, 125)
}

MANUAL_LIMITS = {
    "N": (0, 10000),
    "P": (0, 10000),
    "K": (0, 10000),
    "ph": (0, 14),
    "ec": (0, 100),
    "rainfall": (0, 10000)
}


# ==========================================
# LIVE SENSOR DATA
# ==========================================

sensor_data = {
    "temperature": None,
    "humidity": None,
    "moisture": None,
    "soil_temperature": None
}


# ==========================================
# MANUAL SOIL DATA
# ==========================================

manual_data = {
    "N": None,
    "P": None,
    "K": None,
    "ph": None,
    "ec": None,
    "rainfall": None,
    "crop": "Tomato",
    "soil_type": "Loamy"
}

latest_analysis = None
latest_leaf = None
last_sensor_update = None


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

initialize_database()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def error_response(message, code=400):

    return jsonify({
        "success": False,
        "error": str(message)
    }), code


def validate_number(value, minimum, maximum):

    if isinstance(value, bool):
        raise ValueError("Invalid numeric value")

    number = float(value)

    if not math.isfinite(number):
        raise ValueError("Invalid numeric value")

    if not minimum <= number <= maximum:

        raise ValueError(
            f"Value must be between {minimum} and {maximum}"
        )

    return number


def combined_data():

    with LOCK:

        return {
            **sensor_data,
            **manual_data
        }


def sensor_is_online():

    if not last_sensor_update:
        return False

    try:

        elapsed = (
            datetime.now()
            - datetime.fromisoformat(last_sensor_update)
        ).total_seconds()

        return 0 <= elapsed <= 30

    except (ValueError, TypeError):

        return False


# ==========================================
# SAVE MANUAL SOIL SETTINGS
# ==========================================

def save_manual_settings():

    temp_file = MANUAL_FILE.with_suffix(".tmp")

    temp_file.write_text(
        json.dumps(
            manual_data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temp_file.replace(MANUAL_FILE)


# ==========================================
# RESTORE MANUAL SOIL SETTINGS
# ==========================================

def restore_manual_settings():

    if not MANUAL_FILE.exists():
        return

    try:

        saved = json.loads(
            MANUAL_FILE.read_text(
                encoding="utf-8"
            )
        )

        for key, bounds in MANUAL_LIMITS.items():

            if saved.get(key) is not None:

                manual_data[key] = validate_number(
                    saved[key],
                    bounds[0],
                    bounds[1]
                )

        crop = saved.get("crop")

        if isinstance(crop, str) and crop.strip():

            manual_data["crop"] = crop.strip()

        soil_type = saved.get("soil_type")

        if soil_type in SOIL_TYPES:

            manual_data["soil_type"] = soil_type

        print("[OK] Saved soil settings restored")

    except Exception as error:

        print(
            "Manual settings restore error:",
            error
        )


# ==========================================
# RESTORE PREVIOUS SENSOR READINGS
# ==========================================

def restore_sensor_data():

    global last_sensor_update

    try:

        latest = get_latest_reading(
            field_id=FIELD_ID
        )

        if not latest:
            return

        for key in sensor_data:

            sensor_data[key] = latest.get(key)

        last_sensor_update = latest.get(
            "timestamp"
        )

        print(
            "[OK] Previous sensor readings restored"
        )

    except Exception as error:

        print(
            "Sensor restore error:",
            error
        )


restore_manual_settings()
restore_sensor_data()


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET"])
def home():

    template = TEMPLATE_FOLDER / "index.html"

    if not template.is_file():

        return error_response(
            f"Dashboard template missing: {template}",
            500
        )

    return render_template("index.html")


# ==========================================
# PWA SERVICE WORKER
# ==========================================

@app.route("/sw.js", methods=["GET"])
def service_worker():

    response = send_from_directory(
        app.static_folder,
        "sw.js",
        mimetype="application/javascript"
    )

    response.headers["Service-Worker-Allowed"] = "/"

    response.headers["Cache-Control"] = (
        "no-cache, no-store, must-revalidate"
    )

    return response


# ==========================================
# PWA FILE VERIFICATION
# ==========================================

def pwa_files():

    required_files = [
        "manifest.json",
        "sw.js",
        "icons/icon-192.png",
        "icons/icon-512.png"
    ]

    return {
        name: (STATIC_FOLDER / name).is_file()
        for name in required_files
    }


# ==========================================
# PWA STATUS API
# ==========================================

@app.route("/api/pwa", methods=["GET"])
def pwa_status():

    files = pwa_files()

    return jsonify({

        "success": True,

        "project": PROJECT_NAME,

        "application_type": "Progressive Web App",

        "files": files,

        "files_ready": all(files.values()),

        "https": request.is_secure,

        "service_worker": "/sw.js",

        "manifest": "/static/manifest.json",

        "mode": "Local Offline AI"

    })


# ==========================================
# DISABLE STALE BROWSER CACHE
# ==========================================

@app.after_request
def disable_cache(response):

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, max-age=0"
    )

    return response


# ==========================================
# SERVER HEALTH API
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({

        "success": True,

        "project": PROJECT_NAME,

        "server": "Online",

        "mode": "Local Offline AI",

        "timestamp": datetime.now().isoformat(),

        "database": get_database_stats()

    })


# ==========================================
# FRONTEND FILE CHECK
# ==========================================

@app.route("/api/frontend", methods=["GET"])
def frontend_check():

    return jsonify({

        "success": True,

        "app_file": str(
            Path(__file__).resolve()
        ),

        "template_folder": str(
            TEMPLATE_FOLDER
        ),

        "static_folder": str(
            STATIC_FOLDER
        ),

        "index_html": (
            TEMPLATE_FOLDER / "index.html"
        ).is_file(),

        "style_css": (
            STATIC_FOLDER / "style.css"
        ).is_file(),

        "script_js": (
            STATIC_FOLDER / "script.js"
        ).is_file(),

        "pwa_files": pwa_files()

    })


# ==========================================
# RECEIVE ESP8266 SENSOR DATA
# ==========================================

@app.route("/api/sensors", methods=["POST"])
def receive_sensors():

    global last_sensor_update

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return error_response(
            "Valid JSON object required"
        )

    validated = {}

    try:

        for key, bounds in SENSOR_LIMITS.items():

            if key in data:

                if data[key] is None:

                    validated[key] = None

                else:

                    validated[key] = validate_number(
                        data[key],
                        bounds[0],
                        bounds[1]
                    )

    except (ValueError, TypeError) as error:

        return error_response(error)

    if not validated:

        return error_response(
            "No supported sensor values received"
        )

    if all(
        value is None
        for value in validated.values()
    ):

        return error_response(
            "No valid sensor measurements received"
        )

    try:

        with LOCK:

            new_sensor_data = {
                key: validated.get(key)
                for key in sensor_data
            }

            snapshot = {
                **new_sensor_data,
                **manual_data
            }

            record_id = save_sensor_data(
                snapshot,
                field_id=FIELD_ID
            )

            sensor_data.update(
                new_sensor_data
            )

            last_sensor_update = (
                datetime.now().isoformat()
            )

            manual_snapshot = manual_data.copy()

        return jsonify({

            "success": True,

            "message": "Sensor data received",

            "record_id": record_id,

            "manual_data": manual_snapshot

        })

    except Exception as error:

        app.logger.exception(
            "Sensor storage failed"
        )

        return error_response(
            error,
            500
        )


# ==========================================
# LATEST SENSOR READINGS
# ==========================================

@app.route("/api/sensors/latest", methods=["GET"])
def latest_sensors():

    with LOCK:

        return jsonify({

            "success": True,

            "sensor_status": (
                "Online"
                if sensor_is_online()
                else "Offline"
            ),

            "last_update": last_sensor_update,

            "data": combined_data()

        })


# ==========================================
# SAVE MANUAL SOIL DATA
# ==========================================

@app.route("/api/manual", methods=["POST"])
def update_manual():

    global latest_analysis
    global latest_leaf

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return error_response(
            "Valid JSON object required"
        )

    validated = {}

    try:

        for key, bounds in MANUAL_LIMITS.items():

            if key in data:

                validated[key] = validate_number(
                    data[key],
                    bounds[0],
                    bounds[1]
                )

        if "crop" in data:

            if not isinstance(data["crop"], str):

                raise ValueError(
                    "Invalid crop name"
                )

            crop = data["crop"].strip()

            if not crop or len(crop) > 60:

                raise ValueError(
                    "Invalid crop name"
                )

            validated["crop"] = crop

        if "soil_type" in data:

            soil_type = str(
                data["soil_type"]
            ).strip().title()

            if soil_type not in SOIL_TYPES:

                raise ValueError(
                    "Unsupported soil type"
                )

            validated["soil_type"] = soil_type

    except (ValueError, TypeError) as error:

        return error_response(error)

    if not validated:

        return error_response(
            "No supported manual values received"
        )

    try:

        with LOCK:

            previous = manual_data.copy()

            changed = any(

                previous.get(key) != value

                for key, value
                in validated.items()

            )

            crop_changed = (

                "crop" in validated

                and validated["crop"]
                != previous["crop"]

            )

            manual_data.update(validated)

            try:

                save_manual_settings()

            except Exception:

                manual_data.clear()

                manual_data.update(previous)

                raise

            if changed:

                latest_analysis = None

            if crop_changed:

                latest_leaf = None

            snapshot = manual_data.copy()

        return jsonify({

            "success": True,

            "message": "Manual data saved successfully",

            "data": snapshot

        })

    except Exception as error:

        app.logger.exception(
            "Manual data save failed"
        )

        return error_response(
            error,
            500
        )


# ==========================================
# GET MANUAL DATA
# ==========================================

@app.route("/api/manual", methods=["GET"])
def get_manual():

    with LOCK:

        return jsonify({

            "success": True,

            "data": manual_data.copy()

        })


# ==========================================
# HISTORICAL SENSOR RECORDS
# ==========================================

@app.route("/api/history", methods=["GET"])
def history():

    try:

        limit = int(
            request.args.get("limit", 100)
        )

        limit = max(
            1,
            min(limit, 1000)
        )

    except ValueError:

        return error_response(
            "Invalid history limit"
        )

    try:

        records = get_sensor_history(

            limit=limit,

            field_id=FIELD_ID

        )

        records = sorted(

            records,

            key=lambda item: item["timestamp"]

        )

        return jsonify({

            "success": True,

            "count": len(records),

            "records": records

        })

    except Exception as error:

        return error_response(
            error,
            500
        )


# ==========================================
# SOIL AI ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    global latest_analysis

    with LOCK:

        data = combined_data()

        required = [

            "N",

            "P",

            "K",

            "ph",

            "ec",

            "temperature",

            "humidity",

            "moisture",

            "soil_temperature",

            "rainfall"

        ]

        missing = [

            key

            for key in required

            if data.get(key) is None

        ]

        if missing:

            return jsonify({

                "success": False,

                "error": "Missing input values",

                "missing": missing

            }), 400

        try:

            report = analyze_agriculture(

                data,

                REFERENCE_LIMITS

            )

            soil = report.get(
                "soil_intelligence"
            )

            if soil is None:

                return jsonify({

                    "success": False,

                    "error": "Soil analysis failed",

                    "report": report

                }), 422

            alerts = report.setdefault(
                "alerts",
                []
            )

            nutrient_names = {

                "N": "Nitrogen",

                "P": "Phosphorus",

                "K": "Potassium"

            }


            # ==================================
            # NUTRIENT DEFICIENCY ALERTS
            # ==================================

            for nutrient in soil.get(

                "deficient_nutrients",
                []

            ):

                name = nutrient_names.get(

                    nutrient,

                    nutrient

                )

                alerts.append(

                    f"{name} is below the demo reference range"

                )


            # ==================================
            # EXCESS NUTRIENT ALERTS
            # ==================================

            for nutrient in soil.get(

                "excess_nutrients",
                []

            ):

                name = nutrient_names.get(

                    nutrient,

                    nutrient

                )

                alerts.append(

                    f"{name} is above the demo reference range"

                )


            # ==================================
            # CROP SPECIFIC RECOMMENDATIONS
            # ==================================

            if data["crop"].lower() not in (

                "rice",

                "paddy"

            ):

                natural = soil.get(

                    "priority_1",
                    {}

                )

                natural["recommendations"] = [

                    item

                    for item in natural.get(

                        "recommendations",
                        []

                    )

                    if "azolla" not in str(item).lower()

                ]

                assessment = soil.get(

                    "soil_analysis",
                    {}

                )

                assessment["natural_fertilizers"] = [

                    item

                    for item in assessment.get(

                        "natural_fertilizers",
                        []

                    )

                    if "azolla" not in str(item).lower()

                ]


            # ==================================
            # SENSOR FRESHNESS WARNING
            # ==================================

            if not sensor_is_online():

                alerts.append(

                    "Sensor connection is offline. "
                    "Analysis uses previous readings."

                )

            report["sensor_reference_time"] = (

                last_sensor_update

            )

            report["reference_type"] = (

                "Experimental demonstration limits"

            )

            report["overall_status"] = (

                "Attention Required"

                if alerts

                else "No Immediate Alerts"

            )


            # ==================================
            # SAVE ANALYSIS REPORT
            # ==================================

            save_analysis_report(

                report,

                field_id=FIELD_ID

            )

            latest_analysis = report

            return jsonify({

                "success": True,

                "report": report

            })

        except Exception as error:

            app.logger.exception(
                "Soil AI analysis failed"
            )

            return error_response(

                "Analysis failed: " + str(error),

                500

            )


# ==========================================
# LEAF DISEASE AI
# MOBILE CAMERA AND GALLERY SUPPORT
# ==========================================

@app.route("/api/leaf", methods=["POST"])
def analyze_leaf():

    global latest_leaf

    if "image" not in request.files:

        return error_response(
            "Upload a leaf image"
        )

    uploaded = request.files["image"]

    extension = Path(

        uploaded.filename or ""

    ).suffix.lower()

    allowed_extensions = {

        ".jpg",

        ".jpeg",

        ".png",

        ".webp"

    }

    if extension not in allowed_extensions:

        return error_response(

            "Unsupported image format. "
            "Use JPG, PNG or WEBP."

        )

    filename = uuid4().hex + extension

    image_path = UPLOAD_FOLDER / filename


    # ======================================
    # VALIDATE UPLOADED IMAGE
    # ======================================

    try:

        uploaded.save(image_path)

        with Image.open(image_path) as image:

            if image.width * image.height > 20000000:

                raise ValueError(

                    "Image dimensions too large"

                )

            if image.format not in (

                "JPEG",

                "PNG",

                "WEBP"

            ):

                raise ValueError(

                    "Unsupported image content"

                )

            image.verify()

    except Exception:

        image_path.unlink(
            missing_ok=True
        )

        return error_response(

            "Invalid image file"

        )


    # ======================================
    # RUN LEAF DISEASE PREDICTION
    # ======================================

    try:

        with LOCK:

            prediction = predict_leaf(

                str(image_path)

            )

            if not prediction.get("success"):

                image_path.unlink(
                    missing_ok=True
                )

                return jsonify(
                    prediction
                ), 422

            selected_crop = manual_data[

                "crop"

            ].strip().lower()

            predicted_crop = str(

                prediction.get(
                    "crop",
                    ""
                )

            ).strip().lower()

            if selected_crop != predicted_crop:

                treatment = {

                    "success": False,

                    "message": (

                        "Selected crop and predicted crop "
                        "do not match. Verify the image."

                    )

                }

            else:

                treatment = recommend_treatment(

                    prediction

                )


            # ==================================
            # SAVE LEAF RECORD
            # ==================================

            save_leaf_record(

                prediction,

                image_path=str(image_path),

                field_id=FIELD_ID

            )

            latest_leaf = {

                "prediction": prediction,

                "treatment": treatment,

                "filename": filename,

                "timestamp": datetime.now().isoformat()

            }

            result = latest_leaf.copy()

        return jsonify({

            "success": True,

            **result

        })

    except Exception as error:

        app.logger.exception(

            "Leaf analysis failed"

        )

        return error_response(

            "Leaf analysis failed: " + str(error),

            500

        )


# ==========================================
# PREDICTIVE INTELLIGENCE
# ==========================================

@app.route("/api/predict", methods=["GET"])
def predict():

    demo = request.args.get("demo") == "1"

    field_id = (

        "FORECAST_DEMO"

        if demo

        else FIELD_ID

    )

    try:

        forecast = generate_forecast(

            field_id=field_id

        )

        return jsonify({

            "success": True,

            "simulated_data": demo,

            "forecast": forecast

        })

    except Exception as error:

        app.logger.exception(

            "Forecast failed"

        )

        return error_response(

            "Forecast failed: " + str(error),

            500

        )


# ==========================================
# COMBINED DASHBOARD API
# ==========================================

@app.route("/api/dashboard", methods=["GET"])
def dashboard():

    with LOCK:

        return jsonify({

            "success": True,

            "project": PROJECT_NAME,

            "server_status": "Online",

            "sensor_status": (

                "Online"

                if sensor_is_online()

                else "Offline"

            ),

            "last_sensor_update": last_sensor_update,

            "sensor_data": combined_data(),

            "soil_analysis": latest_analysis,

            "leaf_analysis": latest_leaf,

            "database": get_database_stats()

        })


# ==========================================
# TFT DISPLAY SYNCHRONIZATION
# ==========================================

@app.route("/api/tft", methods=["GET"])
def tft_data():

    with LOCK:

        natural = []

        chemical = []

        nutrient_status = {}

        overall_status = "Not Analyzed"

        disease = None

        confidence = None

        disease_status = None


        # ==================================
        # SOIL AI RESULTS
        # ==================================

        if latest_analysis:

            soil = latest_analysis.get(

                "soil_intelligence"

            ) or {}

            natural = soil.get(

                "priority_1",
                {}

            ).get(

                "recommendations",
                []

            )

            chemical = soil.get(

                "priority_2",
                {}

            ).get(

                "possible_options",
                []

            )

            nutrients = soil.get(

                "soil_analysis",
                {}

            ).get(

                "nutrients",
                {}

            )

            nutrient_status = {

                key: value.get(
                    "status",
                    "Unknown"
                )

                for key, value
                in nutrients.items()

            }

            overall_status = latest_analysis.get(

                "overall_status",

                "Unknown"

            )


        # ==================================
        # LEAF DISEASE RESULTS
        # ==================================

        if latest_leaf:

            prediction = latest_leaf.get(

                "prediction",
                {}

            )

            disease = prediction.get(

                "disease"

            )

            confidence = prediction.get(

                "confidence"

            )

            disease_status = prediction.get(

                "status"

            )


        # ==================================
        # SEND DATA TO ESP8266 MASTER
        # ==================================

        return jsonify({

            "success": True,

            "online": sensor_is_online(),

            "temperature": sensor_data[
                "temperature"
            ],

            "humidity": sensor_data[
                "humidity"
            ],

            "moisture": sensor_data[
                "moisture"
            ],

            "soil_temperature": sensor_data[
                "soil_temperature"
            ],

            "N": manual_data["N"],

            "P": manual_data["P"],

            "K": manual_data["K"],

            "ph": manual_data["ph"],

            "ec": manual_data["ec"],

            "crop": manual_data["crop"],

            "soil_type": manual_data["soil_type"],

            "nutrient_status": nutrient_status,

            "natural_fertilizer": natural[:3],

            "chemical_fertilizer": chemical[:2],

            "disease": disease,

            "confidence": confidence,

            "disease_status": disease_status,

            "overall_status": overall_status,

            "last_sensor_update": last_sensor_update,

            "analysis_time": (

                latest_analysis.get("timestamp")

                if latest_analysis

                else None

            )

        })


# ==========================================
# DATABASE STATISTICS
# ==========================================

@app.route("/api/database/stats", methods=["GET"])
def database_stats():

    return jsonify({

        "success": True,

        "database": get_database_stats()

    })


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def not_found(error):

    return error_response(

        "Requested endpoint not found",

        404

    )


@app.errorhandler(413)
def file_too_large(error):

    return error_response(

        "Upload exceeds the 10 MB request limit",

        413

    )


@app.errorhandler(500)
def internal_error(error):

    return error_response(

        "Internal server error",

        500

    )


# ==========================================
# VERIFY FRONTEND FILES
# ==========================================

def verify_frontend():

    required_files = [

        TEMPLATE_FOLDER / "index.html",

        STATIC_FOLDER / "style.css",

        STATIC_FOLDER / "script.js"

    ]

    missing = []

    print(
        "\nChecking frontend files...\n"
    )

    for file in required_files:

        if file.is_file():

            print(
                "[OK]",
                file.name
            )

        else:

            print(
                "[MISSING]",
                file
            )

            missing.append(file)

    if missing:

        print(
            "\nCreate the missing frontend files."
        )

        return False

    print(
        "\n[OK] All frontend files available"
    )


    # ======================================
    # VERIFY PWA FILES
    # ======================================

    print(
        "\nChecking PWA files...\n"
    )

    files = pwa_files()

    for name, exists in files.items():

        if exists:

            print(
                "[OK]",
                name
            )

        else:

            print(
                "[PWA MISSING]",
                name
            )

    if all(files.values()):

        print(
            "\n[OK] PWA files available"
        )

    else:

        print(

            "\n[WARNING] PWA setup incomplete."

        )

        print(

            "Normal web dashboard will continue working."

        )

    return True


# ==========================================
# START AGRIGUARD+ SERVER
# ==========================================

if __name__ == "__main__":

    print(
        "\n" + "=" * 65
    )

    print(
        "                  AGRIGUARD+"
    )

    print(
        "       SMART AGRICULTURE INTELLIGENCE"
    )

    print(
        "        PROGRESSIVE WEB APPLICATION"
    )

    print(
        "=" * 65
    )

    print(
        "\nProject directory:"
    )

    print(BASE_DIR)

    print(
        "\n[OK] SQLite Database"
    )

    print(
        "[OK] AI Engine Imports"
    )

    print(
        "[OK] Crop Recommendation Engine"
    )

    print(
        "[OK] Fertilizer Intelligence"
    )

    print(
        "[OK] Leaf Disease AI"
    )

    print(
        "[OK] Predictive Intelligence"
    )

    print(
        "[OK] ESP8266 REST API"
    )

    print(
        "[OK] TFT Synchronization API"
    )

    print(
        "[OK] Mobile Image Upload API"
    )

    print(
        "[OK] PWA Service Worker Route"
    )

    if not verify_frontend():

        raise SystemExit(

            "Server stopped: frontend files missing"

        )

    print(
        "\n" + "=" * 65
    )

    print(
        "AGRIGUARD+ SERVER READY"
    )

    print(
        "=" * 65
    )

    print(
        "Dashboard : http://127.0.0.1:5000"
    )

    print(
        "Health    : http://127.0.0.1:5000/api/health"
    )

    print(
        "Frontend  : http://127.0.0.1:5000/api/frontend"
    )

    print(
        "TFT API   : http://127.0.0.1:5000/api/tft"
    )

    print(
        "PWA API   : http://127.0.0.1:5000/api/pwa"
    )

    print(
        "Manifest  : http://127.0.0.1:5000/static/manifest.json"
    )

    print(
        "Worker    : http://127.0.0.1:5000/sw.js"
    )

    print(
        "\nMode: Local Offline AI"
    )

    print(
        "Internet connection not required for local AI"
    )

    print(
        "Mobile and laptop must use the same network"
    )

    print(
        "Full PWA installation requires a secure context"
    )

    print(
        "=" * 65 + "\n"
    )

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False,

        threaded=True,

        use_reloader=False

    )


# ==========================================
# END OF AGRIGUARD+ SERVER
# ==========================================
