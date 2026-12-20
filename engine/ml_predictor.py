
import joblib
import pandas as pd

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

crop_model = joblib.load(
    BASE_DIR / "models" / "crop_model.pkl"
)

fertilizer_model = joblib.load(
    BASE_DIR / "models" / "fertilizer_model.pkl"
)


def predict_crop(data):

    features = pd.DataFrame([{

        "N": data["N"],
        "P": data["P"],
        "K": data["K"],
        "temperature": data["temperature"],
        "humidity": data["humidity"],
        "ph": data["ph"],
        "rainfall": data["rainfall"]

    }])

    probabilities = crop_model.predict_proba(features)[0]

    top_indices = probabilities.argsort()[::-1][:3]

    recommendations = []

    for index in top_indices:

        recommendations.append({

            "crop": str(crop_model.classes_[index]),

            "model_score": round(
                float(probabilities[index]) * 100, 2
            )

        })

    return recommendations


def predict_fertilizer(data):

    crop = data["crop"].strip().title()
    soil = data["soil_type"].strip().title()

    crop_mapping = {
        "Rice": "Paddy",
        "Groundnut": "Ground Nuts",
        "Groundnuts": "Ground Nuts"
    }

    crop = crop_mapping.get(crop, crop)

    supported_crops = [
        "Barley", "Cotton", "Ground Nuts",
        "Maize", "Millets", "Oil seeds",
        "Paddy", "Pulses", "Sugarcane",
        "Tobacco", "Wheat"
    ]

    supported_soils = [
        "Black", "Clayey", "Loamy", "Red", "Sandy"
    ]

    crop_lookup = {
        name.lower(): name for name in supported_crops
    }

    crop = crop_lookup.get(crop.lower(), crop)

    if crop not in supported_crops:
        return {
            "status": "unsupported_crop",
            "fertilizer": None
        }

    if soil not in supported_soils:
        return {
            "status": "unsupported_soil",
            "fertilizer": None
        }

    features = pd.DataFrame([{

        "Temperature": data["temperature"],
        "Humidity": data["humidity"],
        "Moisture": data["moisture"],
        "Soil Type": soil,
        "Crop Type": crop,
        "Nitrogen": data["N"],
        "Potassium": data["K"],
        "Phosphorus": data["P"]

    }])

    prediction = fertilizer_model.predict(features)[0]

    probabilities = fertilizer_model.predict_proba(
        features
    )[0]

    return {

        "status": "success",

        "fertilizer": str(prediction),

        "model_score": round(
            float(max(probabilities)) * 100, 2
        ),

        "priority": 2,

        "note": "Experimental ML prediction, not a prescription"

    }
