
import numpy as np

from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from database.db_manager import get_sensor_history

# ==========================================
# CONFIGURATION
# ==========================================

MIN_RECORDS = 6
MIN_HISTORY_HOURS = 1

FORECAST_HOURS = [1, 3, 6]

# Demonstration threshold
MOISTURE_THRESHOLD = 30

# ==========================================
# PREDICT INDIVIDUAL SENSOR PARAMETER
# ==========================================

def predict_parameter(
    history,
    parameter,
    minimum=None,
    maximum=None
):

    timestamps = []
    values = []

    for record in history:

        value = record.get(parameter)

        if value is None:
            continue

        try:

            value = float(value)

            timestamp = datetime.fromisoformat(
                record["timestamp"]
            )

            if not np.isfinite(value):
                continue

            timestamps.append(timestamp)
            values.append(value)

        except (ValueError, TypeError, KeyError):
            continue

    if len(values) < MIN_RECORDS:

        return {
            "status": "insufficient_data",
            "parameter": parameter,
            "available_records": len(values),
            "required_records": MIN_RECORDS
        }

    start_time = timestamps[0]

    hours = np.array([

        (timestamp - start_time).total_seconds() / 3600

        for timestamp in timestamps

    ])

    history_duration = float(hours[-1] - hours[0])

    if history_duration < MIN_HISTORY_HOURS:

        return {
            "status": "insufficient_history_duration",
            "parameter": parameter,
            "history_hours": round(history_duration, 2)
        }

    X = hours.reshape(-1, 1)

    y = np.array(values)

    # ======================================
    # LINEAR REGRESSION
    # ======================================

    model = LinearRegression()

    model.fit(X, y)

    slope = float(model.coef_[0])

    fitted = model.predict(X)

    score = float(r2_score(y, fitted))

    current = float(values[-1])

    # ======================================
    # TREND IDENTIFICATION
    # ======================================

    if slope > 0.1:

        trend = "Increasing"

    elif slope < -0.1:

        trend = "Decreasing"

    else:

        trend = "Stable"

    # ======================================
    # FUTURE FORECAST
    # ======================================

    forecasts = []

    for future_hour in FORECAST_HOURS:

        future_x = np.array([

            [hours[-1] + future_hour]

        ])

        prediction = float(
            model.predict(future_x)[0]
        )

        if minimum is not None:

            prediction = max(
                minimum,
                prediction
            )

        if maximum is not None:

            prediction = min(
                maximum,
                prediction
            )

        forecasts.append({

            "after_hours": future_hour,

            "timestamp": (
                timestamps[-1]
                + timedelta(hours=future_hour)
            ).isoformat(),

            "predicted_value": round(
                prediction,
                2
            )

        })

    return {

        "status": "success",

        "parameter": parameter,

        "current_value": round(current, 2),

        "trend": trend,

        "change_per_hour": round(slope, 3),

        "historical_fit_r2": round(score, 4),

        "records_used": len(values),

        "history_hours": round(
            history_duration, 2
        ),

        "last_reading_time":
            timestamps[-1].isoformat(),

        "forecast": forecasts

    }


# ==========================================
# IRRIGATION REQUIREMENT ESTIMATION
# ==========================================

def predict_irrigation(moisture_result):

    if moisture_result.get("status") != "success":

        return {
            "status": "insufficient_data",
            "message": "Collect more soil moisture readings"
        }

    current = moisture_result["current_value"]

    slope = moisture_result["change_per_hour"]

    score = moisture_result["historical_fit_r2"]

    if current <= MOISTURE_THRESHOLD:

        return {

            "status": "check_irrigation_now",

            "current_moisture": current,

            "threshold": MOISTURE_THRESHOLD,

            "message":
                "Soil moisture is below the demo threshold. "
                "Check crop irrigation requirements."

        }

    if slope >= -0.1:

        return {

            "status": "no_immediate_alert",

            "message":
                "Soil moisture is stable or increasing."

        }

    if score < 0.6:

        return {

            "status": "uncertain_forecast",

            "message":
                "Moisture trend is inconsistent. "
                "More observations are required."

        }

    hours_remaining = (

        current - MOISTURE_THRESHOLD

    ) / abs(slope)

    if hours_remaining > 6:

        return {

            "status": "outside_forecast_window",

            "message":
                "Threshold crossing is not expected "
                "within the next six hours."

        }

    estimated_time = (

        datetime.fromisoformat(
            moisture_result["last_reading_time"]
        )

        + timedelta(hours=hours_remaining)

    )

    return {

        "status": "early_warning",

        "current_moisture": current,

        "threshold": MOISTURE_THRESHOLD,

        "estimated_hours_remaining":
            round(hours_remaining, 2),

        "estimated_threshold_time":
            estimated_time.isoformat(),

        "message":
            "Soil moisture may reach the minimum "
            "threshold in approximately "
            + str(round(hours_remaining, 2))
            + " hours."

    }


# ==========================================
# ENVIRONMENTAL DISEASE RISK
# ==========================================

def assess_environmental_risk(latest):

    temperature = latest.get("temperature")

    humidity = latest.get("humidity")

    moisture = latest.get("moisture")

    alerts = []

    if temperature is None or humidity is None:

        return {

            "status": "insufficient_data",

            "risk": "Unknown",

            "alerts": []

        }

    if humidity >= 85 and 18 <= temperature <= 30:

        risk = "High environmental risk"

        alerts.append(
            "High humidity and suitable temperature "
            "may favour some fungal diseases."
        )

    elif humidity >= 75:

        risk = "Moderate environmental risk"

        alerts.append(
            "Monitor leaf wetness and ventilation."
        )

    else:

        risk = "Low indicator-based risk"

    if moisture is not None and moisture > 80:

        alerts.append(
            "High soil moisture. Check field drainage."
        )

    return {

        "status": "success",

        "risk": risk,

        "temperature": temperature,

        "humidity": humidity,

        "alerts": alerts,

        "disclaimer":
            "General environmental indicators only. "
            "Not a disease diagnosis or validated "
            "crop-specific disease forecast."

    }


# ==========================================
# COMPLETE PREDICTIVE INTELLIGENCE
# ==========================================

def generate_forecast(field_id="FIELD_01"):

    history = get_sensor_history(

        limit=200,

        field_id=field_id

    )

    if not history:

        return {

            "status": "no_data",

            "field_id": field_id

        }

    moisture = predict_parameter(

        history,

        "moisture",

        minimum=0,

        maximum=100

    )

    temperature = predict_parameter(

        history,

        "temperature"

    )

    humidity = predict_parameter(

        history,

        "humidity",

        minimum=0,

        maximum=100

    )

    soil_temperature = predict_parameter(

        history,

        "soil_temperature"

    )

    irrigation = predict_irrigation(
        moisture
    )

    disease_risk = assess_environmental_risk(
        history[-1]
    )

    return {

        "project": "AgriSense AI",

        "engine": "Predictive Intelligence",

        "field_id": field_id,

        "records_available": len(history),

        "generated_at": datetime.now().isoformat(),

        "forecast_reference_time":
            history[-1]["timestamp"],

        "soil_moisture": moisture,

        "air_temperature": temperature,

        "humidity": humidity,

        "soil_temperature": soil_temperature,

        "irrigation": irrigation,

        "environmental_risk": disease_risk,

        "disclaimer":
            "Experimental short-term linear forecast. "
            "Historical fit is not forecast accuracy. "
            "Rainfall, irrigation and weather changes "
            "may invalidate predictions."

    }
