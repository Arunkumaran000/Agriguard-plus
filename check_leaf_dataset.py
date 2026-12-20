
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent

DATASET = BASE_DIR / "datasets" / "leaf_images"

print("=" * 60)
print("AGRISENSE AI - LEAF DATASET CHECK")
print("=" * 60)

if not DATASET.exists():
    print("ERROR: Leaf dataset folder not found!")
    exit(1)

total_images = 0
total_classes = 0
invalid_images = 0

extensions = {".jpg", ".jpeg", ".png", ".bmp"}

for folder in sorted(DATASET.iterdir()):

    if not folder.is_dir():
        continue

    images = [
        file for file in folder.rglob("*")
        if file.suffix.lower() in extensions
    ]

    if not images:
        continue

    total_classes += 1
    total_images += len(images)

    print(f"{folder.name:45} : {len(images)}")

    for file in images:

        try:
            with Image.open(file) as img:
                img.verify()

        except Exception:
            invalid_images += 1
            print("Invalid image:", file)

print("\n" + "=" * 60)

print("Total Classes :", total_classes)
print("Total Images  :", total_images)
print("Invalid Images:", invalid_images)

if total_classes >= 2 and invalid_images == 0:
    print("\nLEAF DATASET CHECK PASSED")
else:
    print("\nCHECK DATASET STRUCTURE OR INVALID IMAGES")

print("=" * 60)
