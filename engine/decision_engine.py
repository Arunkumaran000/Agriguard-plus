
from .soil_analysis import analyze_soil
from .ml_predictor import predict_crop, predict_fertilizer


def generate_recommendation(data, reference_limits):

    soil_result = analyze_soil(
        data,
        reference_limits
    )

    crop_result = predict_crop(data)

    deficiencies = [

        nutrient

        for nutrient, details
        in soil_result["nutrients"].items()

        if details["status"] == "LOW"

    ]

    excess = [

        nutrient

        for nutrient, details
        in soil_result["nutrients"].items()

        if details["status"] == "HIGH"

    ]

    if deficiencies and not excess:

        fertilizer_result = predict_fertilizer(data)

    else:

        fertilizer_result = {
            "status": "withheld",
            "fertilizer": None,
            "note": "No identified deficiency or nutrient excess present"
        }

    return {

        "project": "AgriSense AI",

        "soil_analysis": soil_result,

        "crop_recommendations": crop_result,

        "deficient_nutrients": deficiencies,

        "excess_nutrients": excess,

        "priority_1": {
            "type": "Natural",
            "recommendations":
                soil_result["natural_fertilizers"]
        },

        "priority_2": {
            "type": "Chemical",
            "possible_options":
                soil_result["chemical_fertilizers"],
            "experimental_ml_prediction":
                fertilizer_result
        }

    }
