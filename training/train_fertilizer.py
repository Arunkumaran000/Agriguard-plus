
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "datasets" / "fertilizer_prediction.csv"
MODEL_PATH = BASE_DIR / "models" / "fertilizer_model.pkl"

MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

# ==========================================
# LOAD AND CLEAN DATA
# ==========================================

df = pd.read_csv(DATA_PATH)

df.columns = df.columns.str.strip()

df = df.rename(columns={
    "Temparature": "Temperature",
    "Phosphorous": "Phosphorus"
})

print("=" * 60)
print("AGRISENSE AI - FERTILIZER MODEL TRAINING")
print("=" * 60)

print("Total records:", len(df))

print("\nAvailable Soil Types:")
print(sorted(df["Soil Type"].unique()))

print("\nAvailable Crop Types:")
print(sorted(df["Crop Type"].unique()))

print("\nAvailable Fertilizers:")
print(sorted(df["Fertilizer Name"].unique()))

# ==========================================
# INPUT AND OUTPUT
# ==========================================

features = [
    "Temperature",
    "Humidity",
    "Moisture",
    "Soil Type",
    "Crop Type",
    "Nitrogen",
    "Potassium",
    "Phosphorus"
]

X = df[features]
y = df["Fertilizer Name"]

# ==========================================
# PREPROCESSING
# ==========================================

categorical_features = [
    "Soil Type",
    "Crop Type"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "category",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)

# ==========================================
# TRAIN TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# ==========================================
# RANDOM FOREST PIPELINE
# ==========================================

model = Pipeline([
    ("preprocessing", preprocessor),

    ("classifier", RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced"
    ))
])

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining fertilizer model...")

model.fit(X_train, y_train)

# ==========================================
# EVALUATION
# ==========================================

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# ==========================================
# SAVE MODEL
# ==========================================

joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")
print("Location:", MODEL_PATH)

print("\nFERTILIZER MODEL TRAINING COMPLETED")
