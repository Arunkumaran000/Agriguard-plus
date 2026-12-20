
import json

from engine.agriculture_engine import analyze_agriculture

print("=" * 60)
print("AGRISENSE AI - INTEGRATED INTELLIGENCE")
print("=" * 60)

# =====================================
# SAMPLE SENSOR AND MANUAL INPUT DATA
# =====================================

data = {

    "N": 20,
    "P": 15,
    "K": 40,

    "ph": 6.5,
    "ec": 0.8,

    "temperature": 28,
    "humidity": 65,

    "moisture": 45,
    "soil_temperature": 26,

    "rainfall": 120,

    "crop": "Tomato",
    "soil_type": "Loamy"

}

# =====================================
# DEMONSTRATION REFERENCE LIMITS
# =====================================

reference_limits = {

    "N": (40, 80),
    "P": (20, 50),
    "K": (30, 60)

}

# =====================================
# LEAF IMAGE
# =====================================

image_path = "uploads/tomato.jpeg"

# =====================================
# RUN COMPLETE ANALYSIS
# =====================================

report = analyze_agriculture(
    data,
    reference_limits,
    image_path
)

print("\nCOMPLETE AGRICULTURE REPORT\n")

print(json.dumps(
    report,
    indent=4,
    default=str
))

print("\n" + "=" * 60)

print("Overall Status:", report["overall_status"])

print("\nALERTS:")

for alert in report["alerts"]:

    print("-", alert)

print("=" * 60)
