
import json

from pathlib import Path

from engine.leaf_engine import predict_leaf

print("=" * 60)
print("AGRISENSE AI - LEAF INTELLIGENCE")
print("=" * 60)

while True:

    image_path = input(
        "\nEnter leaf image path (or exit): "
    ).strip().strip('"').strip("'")

    if image_path.lower() == "exit":
        break

    if not Path(image_path).is_file():

        print("ERROR: Image not found!")

        continue

    result = predict_leaf(image_path)

    print("\n" + "=" * 60)

    if not result["success"]:

        print("ERROR:", result["error"])

        continue

    print("Crop       :", result["crop"])

    print("Disease    :", result["disease"])

    print("Status     :", result["status"])

    print("Confidence :", result["confidence"], "%")

    print("\nTOP 3 PREDICTIONS:")

    for item in result["top_predictions"]:

        print(
            item["crop"],
            "-",
            item["disease"],
            ":",
            item["confidence"],
            "%"
        )

    print("\nJSON OUTPUT:")

    print(json.dumps(result, indent=4))

    print("=" * 60)
