
import json

from engine.predictive_engine import generate_forecast

print("=" * 60)
print("AGRISENSE AI - PREDICTIVE INTELLIGENCE")
print("=" * 60)

report = generate_forecast(
    field_id="FORECAST_DEMO"
)

print(json.dumps(
    report,
    indent=4
))

if report.get("status") == "no_data":

    print("No historical data available")

else:

    print("\n" + "=" * 60)

    print("PREDICTIVE SUMMARY")

    print("=" * 60)

    parameters = [

        "soil_moisture",

        "air_temperature",

        "humidity",

        "soil_temperature"

    ]

    for parameter in parameters:

        result = report[parameter]

        print("\n", parameter.upper())

        if result["status"] != "success":

            print("Status:", result["status"])

            continue

        print("Current:", result["current_value"])

        print("Trend:", result["trend"])

        print(
            "Change per hour:",
            result["change_per_hour"]
        )

        for item in result["forecast"]:

            print(

                "After",

                item["after_hours"],

                "hours:",

                item["predicted_value"]

            )

    print("\nIRRIGATION ALERT:")

    print(report["irrigation"]["message"])

    print("\nENVIRONMENTAL DISEASE RISK:")

    print(report["environmental_risk"]["risk"])

    print("\n" + "=" * 60)
