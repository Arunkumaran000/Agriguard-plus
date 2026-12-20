
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"

files = [
    "crop_recommendation.csv",
    "fertilizer_prediction.csv"
]

for file in files:

    path = DATA_DIR / file

    print("\n" + "=" * 60)
    print("DATASET:", file)
    print("=" * 60)

    if not path.exists():
        print("ERROR: Dataset not found!")
        continue

    df = pd.read_csv(path)

    print("\nTotal Records:", len(df))
    print("Total Columns:", len(df.columns))

    print("\nCOLUMN NAMES:")
    print(df.columns.tolist())

    print("\nFIRST 5 RECORDS:")
    print(df.head().to_string())

    print("\nMISSING VALUES:")
    print(df.isnull().sum())

    print("\nDUPLICATE RECORDS:")
    print(df.duplicated().sum())

    print("\nDATA TYPES:")
    print(df.dtypes)

    print("\nDATASET LOADED SUCCESSFULLY")

print("\nAGRISENSE DATASET CHECK COMPLETED")
