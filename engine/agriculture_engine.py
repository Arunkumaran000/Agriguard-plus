
from engine.decision_engine import generate_recommendation
from engine.leaf_engine import predict_leaf
from engine.disease_management import recommend_treatment

from datetime import datetime


def analyze_agriculture(data, reference_limits, image_path=None):

    report = {
        "project": "AgriSense AI",
        "timestamp": datetime.now().isoformat(),
        "selected_crop": data.get("crop", "Unknown"),
        "soil_type": data.get("soil_type", "Unknown"),
        "sensor_data": data,
        "soil_intelligence": None,
        "leaf_intelligence": None,
        "disease_management": None,
        "alerts": []
    }

    # =====================================
    # SOIL AND FERTILIZER INTELLIGENCE
    # =====================================

    try:

        report["soil_intelligence"] = (
            generate_recommendation(
                data,
                reference_limits
            )
        )

    except Exception as error:

        report["alerts"].append(
            "Soil analysis error: " + str(error)
        )

    # =====================================
    # LEAF DISEASE INTELLIGENCE
    # =====================================

    if image_path:

        prediction = predict_leaf(image_path)

        report["leaf_intelligence"] = prediction

        if prediction.get("success"):

            selected_crop = str(
                data.get("crop", "")
            ).strip().lower()

            predicted_crop = str(
                prediction.get("crop", "")
            ).strip().lower()

            if selected_crop and selected_crop != predicted_crop:

                report["alerts"].append(
                    "Selected crop and predicted leaf crop "
                    "do not match. Verify the uploaded image."
                )

            elif prediction.get("status") == "Uncertain":

                report["alerts"].append(
                    "Leaf prediction is uncertain. "
                    "Upload a clearer image."
                )

            else:

                report["disease_management"] = (
                    recommend_treatment(prediction)
                )

                if prediction["disease"] != "Healthy":

                    report["alerts"].append(
                        "Possible plant disease: "
                        + prediction["disease"]
                    )

        else:

            report["alerts"].append(
                "Leaf image analysis failed."
            )

    # =====================================
    # ENVIRONMENTAL MONITORING
    # Demonstration thresholds only
    # =====================================

    temperature = data.get("temperature")
    humidity = data.get("humidity")
    moisture = data.get("moisture")

    if temperature is not None:

        if temperature > 35:

            report["alerts"].append(
                "High ambient temperature."
            )

        elif temperature < 10:

            report["alerts"].append(
                "Low ambient temperature."
            )

    if humidity is not None and humidity > 85:

        report["alerts"].append(
            "High humidity. Monitor fungal disease risk."
        )

    if moisture is not None:

        if moisture < 25:

            report["alerts"].append(
                "Low soil moisture. Check irrigation need."
            )

        elif moisture > 80:

            report["alerts"].append(
                "High soil moisture. Check drainage."
            )

    # =====================================
    # FINAL STATUS
    # =====================================

    if report["alerts"]:

        report["overall_status"] = "Attention Required"

    else:

        report["overall_status"] = "No Immediate Alerts"

    report["disclaimer"] = (
        "Prototype decision-support system. "
        "Verify recommendations using soil tests, "
        "crop-specific limits and agricultural experts."
    )

    return report
