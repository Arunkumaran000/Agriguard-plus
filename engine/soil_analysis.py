
from .fertilizer_knowledge import FERTILIZER_KNOWLEDGE

import math


def analyze_soil(data, reference_limits):

    result = {
        "crop": data["crop"],
        "soil_type": data["soil_type"],
        "nutrients": {},
        "natural_fertilizers": [],
        "chemical_fertilizers": [],
        "warnings": [],
        "recommendations": []
    }

    # =====================================
    # NPK ANALYSIS
    # =====================================

    for nutrient in ["N", "P", "K"]:

        value = float(data[nutrient])

        if not math.isfinite(value) or value < 0:
            raise ValueError(f"Invalid {nutrient} reading")

        low, high = reference_limits[nutrient]

        knowledge = FERTILIZER_KNOWLEDGE[nutrient]

        if value < low:

            status = "LOW"

            result["natural_fertilizers"].extend(
                knowledge["natural"]
            )

            result["chemical_fertilizers"].extend(
                knowledge["chemical"]
            )

            result["recommendations"].append(
                f"{knowledge['name']} is below "
                "the selected reference range."
            )

        elif value > high:

            status = "HIGH"

            result["warnings"].append(
                f"Avoid unnecessary {knowledge['name']} "
                "application."
            )

        else:

            status = "NORMAL"

        result["nutrients"][nutrient] = {
            "name": knowledge["name"],
            "value": value,
            "status": status,
            "reference_min": low,
            "reference_max": high,
            "benefit": knowledge["benefit"]
        }

    # =====================================
    # PH ANALYSIS
    # =====================================

    ph = float(data["ph"])

    if not math.isfinite(ph) or not 0 <= ph <= 14:
        raise ValueError("Invalid pH value")

    if ph < 5.5:

        ph_status = "ACIDIC"

        result["warnings"].append(
            "Check crop-specific pH requirements. "
            "Avoid unverified soil amendments."
        )

    elif ph > 7.5:

        ph_status = "ALKALINE"

        result["warnings"].append(
            "Avoid alkaline amendments such as wood ash "
            "without a soil test recommendation."
        )

    else:

        ph_status = "GENERAL MODERATE RANGE"

    result["ph"] = {
        "value": ph,
        "status": ph_status
    }

    # =====================================
    # EC ANALYSIS
    # =====================================

    ec = float(data["ec"])

    if not math.isfinite(ec) or ec < 0:
        raise ValueError("Invalid EC value")

    result["ec"] = {
        "value": ec,
        "unit": "dS/m",
        "status": "Requires crop and test-method reference"
    }

    # =====================================
    # SENSOR READINGS
    # =====================================

    result["environment"] = {
        "soil_moisture": data["moisture"],
        "soil_temperature": data["soil_temperature"],
        "air_temperature": data["temperature"],
        "humidity": data["humidity"]
    }

    # =====================================
    # REMOVE DUPLICATES
    # =====================================

    result["natural_fertilizers"] = list(
        dict.fromkeys(result["natural_fertilizers"])
    )

    result["chemical_fertilizers"] = list(
        dict.fromkeys(result["chemical_fertilizers"])
    )

    # =====================================
    # RECOMMENDATION PRIORITY
    # =====================================

    result["priority_1"] = "Natural fertilizers"

    result["priority_2"] = (
        "Chemical fertilizers only when additional "
        "nutrient supplementation is justified"
    )

    result["disclaimer"] = (
        "Prototype assessment. Verify soil test units, "
        "crop requirements, salinity and fertilizer dosage "
        "before field application."
    )

    return result
