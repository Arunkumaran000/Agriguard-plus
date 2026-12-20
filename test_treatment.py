
from pathlib import Path

from engine.leaf_engine import predict_leaf
from engine.disease_management import recommend_treatment

print("=" * 60)
print("AGRISENSE AI - DISEASE MANAGEMENT")
print("=" * 60)

while True:

    path = input(
        "\nEnter leaf image path (or exit): "
    ).strip().strip('"').strip("'")

    if path.lower() == "exit":
        break

    if not Path(path).is_file():
        print("Image not found!")
        continue

    prediction = predict_leaf(path)

    result = recommend_treatment(prediction)

    if not result["success"]:
        print(result["message"])
        continue

    print("\n" + "=" * 60)

    print("Crop       :", result["crop"])
    print("Disease    :", result["disease"])
    print("Confidence :", result["confidence"], "%")
    print("Cause      :", result["cause"])

    print("\nPRIORITY 1 - NATURAL MANAGEMENT")

    for i, item in enumerate(
        result["priority_1"]["recommendations"], 1
    ):
        print(f"{i}. {item}")

    print("\nPRIORITY 2 - CHEMICAL MANAGEMENT")

    for i, item in enumerate(
        result["priority_2"]["recommendations"], 1
    ):
        print(f"{i}. {item}")

    print("\nPREVENTIVE MEASURES")

    for i, item in enumerate(
        result["prevention"], 1
    ):
        print(f"{i}. {item}")

    print("\nNOTE:", result["warning"])

    print("=" * 60)
