
import json

from engine.decision_engine import generate_recommendation

# ==========================================
# SAMPLE SENSOR AND MANUAL INPUT
# ==========================================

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

    "soil_type": "Loamy",
    "crop": "Maize"
}

# ==========================================
# DEMONSTRATION REFERENCE LIMITS ONLY
# NOT VALIDATED AGRICULTURAL THRESHOLDS
# ==========================================

reference_limits = {

    "N": (40, 80),
    "P": (20, 50),
    "K": (30, 60)

}

# ==========================================
# RUN AI ENGINE
# ==========================================

result = generate_recommendation(
    data,
    reference_limits
)

print("=" * 60)
print("       AGRISENSE AI - SOIL INTELLIGENCE")
print("=" * 60)

print(json.dumps(result, indent=4))

print("\nAI ANALYSIS COMPLETED")
