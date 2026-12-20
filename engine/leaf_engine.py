
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
import numpy as np
import tensorflow as tf

from pathlib import Path
from PIL import Image, ImageOps

# ==========================================
# MODEL CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "leaf_model.keras"

CLASS_PATH = BASE_DIR / "models" / "leaf_classes.json"

IMG_SIZE = 160

CONFIDENCE_THRESHOLD = 0.75

# ==========================================
# LOAD TRAINED MODEL
# ==========================================

print("Loading AgriSense Leaf AI Model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

with open(CLASS_PATH, "r", encoding="utf-8") as file:

    class_names = json.load(file)

print("Leaf AI Model Loaded Successfully")

# ==========================================
# DISEASE LABELS
# ==========================================

DISEASES = {

    "Pepper__bell___Bacterial_spot":
        ("Bell Pepper", "Bacterial Spot"),

    "Pepper__bell___healthy":
        ("Bell Pepper", "Healthy"),

    "Potato___Early_blight":
        ("Potato", "Early Blight"),

    "Potato___healthy":
        ("Potato", "Healthy"),

    "Potato___Late_blight":
        ("Potato", "Late Blight"),

    "Tomato__Target_Spot":
        ("Tomato", "Target Spot"),

    "Tomato__Tomato_mosaic_virus":
        ("Tomato", "Mosaic Virus"),

    "Tomato__Tomato_YellowLeaf__Curl_Virus":
        ("Tomato", "Yellow Leaf Curl Virus"),

    "Tomato_Bacterial_spot":
        ("Tomato", "Bacterial Spot"),

    "Tomato_Early_blight":
        ("Tomato", "Early Blight"),

    "Tomato_healthy":
        ("Tomato", "Healthy"),

    "Tomato_Late_blight":
        ("Tomato", "Late Blight"),

    "Tomato_Leaf_Mold":
        ("Tomato", "Leaf Mold"),

    "Tomato_Septoria_leaf_spot":
        ("Tomato", "Septoria Leaf Spot"),

    "Tomato_Spider_mites_Two_spotted_spider_mite":
        ("Tomato", "Spider Mites")

}

# ==========================================
# IMAGE PREDICTION
# ==========================================

def predict_leaf(image_path):

    try:

        with Image.open(image_path) as source:

            image = ImageOps.exif_transpose(source)

            image = image.convert("RGB")

            image_array = np.asarray(
                image,
                dtype=np.float32
            )

        image_array = tf.image.resize(
            image_array,
            [IMG_SIZE, IMG_SIZE]
        )

        image_array = tf.expand_dims(
            image_array,
            axis=0
        )

        # Do not divide by 255.
        # MobileNetV3 includes preprocessing.

        predictions = model.predict(
            image_array,
            verbose=0
        )[0]

        index = int(np.argmax(predictions))

        confidence = float(predictions[index])

        predicted_class = class_names[index]

        crop, disease = DISEASES.get(
            predicted_class,
            ("Unknown", predicted_class)
        )

        if confidence < CONFIDENCE_THRESHOLD:

            status = "Uncertain"

        elif disease == "Healthy":

            status = "Likely Healthy"

        else:

            status = "Possible Disease"

        # Top 3 predictions

        top_indices = np.argsort(
            predictions
        )[-3:][::-1]

        alternatives = []

        for i in top_indices:

            name = class_names[int(i)]

            alt_crop, alt_disease = DISEASES.get(
                name,
                ("Unknown", name)
            )

            alternatives.append({

                "crop": alt_crop,

                "disease": alt_disease,

                "confidence": round(
                    float(predictions[i]) * 100,
                    2
                )

            })

        return {

            "success": True,

            "crop": crop,

            "disease": disease,

            "status": status,

            "confidence": round(
                confidence * 100,
                2
            ),

            "predicted_class": predicted_class,

            "top_predictions": alternatives,

            "supported_crops": [
                "Tomato",
                "Potato",
                "Bell Pepper"
            ]

        }

    except Exception as error:

        return {

            "success": False,

            "error": str(error)

        }
