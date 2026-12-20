
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json
import random
import numpy as np
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "datasets" / "leaf_images"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "leaf_model.keras"
CLASS_PATH = MODEL_DIR / "leaf_classes.json"

IMG_SIZE = 160
BATCH_SIZE = 32
EPOCHS = 10
MAX_IMAGES_PER_CLASS = 1000
SEED = 42

random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)

print("=" * 60)
print("AGRISENSE AI - LEAF MODEL TRAINING")
print("=" * 60)

# ==========================================
# LOAD DATASET
# ==========================================

extensions = {".jpg", ".jpeg", ".png"}

class_folders = sorted([
    folder for folder in DATA_DIR.iterdir()
    if folder.is_dir()
    and folder.name.lower() != "plantvillage"
])

class_names = []
image_paths = []
labels = []

for folder in class_folders:

    images = sorted([
        file for file in folder.iterdir()
        if file.is_file()
        and file.suffix.lower() in extensions
    ])

    if not images:
        continue

    class_index = len(class_names)

    class_names.append(folder.name)

    random.shuffle(images)

    images = images[:MAX_IMAGES_PER_CLASS]

    image_paths.extend([str(file) for file in images])

    labels.extend([class_index] * len(images))

    print(f"{folder.name}: {len(images)} images")

NUM_CLASSES = len(class_names)

if NUM_CLASSES < 2:
    raise ValueError("At least two classes are required")

print("\nTotal classes:", NUM_CLASSES)
print("Selected images:", len(image_paths))

# ==========================================
# TRAIN VALIDATION TEST SPLIT
# ==========================================

train_paths, temp_paths, train_labels, temp_labels = (
    train_test_split(
        image_paths,
        labels,
        test_size=0.30,
        random_state=SEED,
        stratify=labels
    )
)

val_paths, test_paths, val_labels, test_labels = (
    train_test_split(
        temp_paths,
        temp_labels,
        test_size=0.50,
        random_state=SEED,
        stratify=temp_labels
    )
)

print("\nTraining images:", len(train_paths))
print("Validation images:", len(val_paths))
print("Testing images:", len(test_paths))

# ==========================================
# IMAGE PREPROCESSING
# ==========================================

def load_image(path, label):

    image = tf.io.read_file(path)

    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        [IMG_SIZE, IMG_SIZE]
    )

    image = tf.cast(image, tf.float32)

    return image, label


def create_dataset(paths, labels, training=False):

    dataset = tf.data.Dataset.from_tensor_slices(
        (paths, labels)
    )

    if training:
        dataset = dataset.shuffle(
            min(len(paths), 2000),
            seed=SEED
        )

    dataset = dataset.map(
        load_image,
        num_parallel_calls=tf.data.AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)

    return dataset.prefetch(tf.data.AUTOTUNE)


train_ds = create_dataset(
    train_paths, train_labels, True
)

val_ds = create_dataset(
    val_paths, val_labels
)

test_ds = create_dataset(
    test_paths, test_labels
)

# ==========================================
# DATA AUGMENTATION
# ==========================================

augmentation = tf.keras.Sequential([

    tf.keras.layers.RandomFlip("horizontal"),

    tf.keras.layers.RandomRotation(0.1),

    tf.keras.layers.RandomZoom(0.1),

    tf.keras.layers.RandomContrast(0.1)

], name="augmentation")

# ==========================================
# MOBILENETV3 TRANSFER LEARNING
# ==========================================

base_model = tf.keras.applications.MobileNetV3Small(

    input_shape=(IMG_SIZE, IMG_SIZE, 3),

    include_top=False,

    weights="imagenet",

    include_preprocessing=True

)

base_model.trainable = False

inputs = tf.keras.Input(
    shape=(IMG_SIZE, IMG_SIZE, 3)
)

x = augmentation(inputs)

x = base_model(x, training=False)

x = tf.keras.layers.GlobalAveragePooling2D()(x)

x = tf.keras.layers.Dense(
    128,
    activation="relu"
)(x)

x = tf.keras.layers.Dropout(0.3)(x)

outputs = tf.keras.layers.Dense(
    NUM_CLASSES,
    activation="softmax"
)(x)

model = tf.keras.Model(inputs, outputs)

# ==========================================
# COMPILE MODEL
# ==========================================

model.compile(

    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),

    loss="sparse_categorical_crossentropy",

    metrics=["accuracy"]

)

model.summary()

# ==========================================
# CALLBACKS
# ==========================================

callbacks = [

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ModelCheckpoint(
        str(MODEL_PATH),
        monitor="val_loss",
        save_best_only=True
    ),

    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=2,
        min_lr=0.000001
    ),

    tf.keras.callbacks.CSVLogger(
        str(MODEL_DIR / "leaf_training_log.csv")
    )

]

# ==========================================
# TRAIN MODEL
# ==========================================

print("\nStarting MobileNetV3 training...\n")

history = model.fit(

    train_ds,

    validation_data=val_ds,

    epochs=EPOCHS,

    callbacks=callbacks

)

# ==========================================
# EVALUATE BEST MODEL
# ==========================================

model = tf.keras.models.load_model(MODEL_PATH)

loss, accuracy = model.evaluate(test_ds)

print("\n" + "=" * 60)

print("TEST ACCURACY:", round(accuracy * 100, 2), "%")

print("TEST LOSS:", round(loss, 4))

# ==========================================
# CLASSIFICATION REPORT
# ==========================================

predictions = model.predict(test_ds)

predicted_labels = np.argmax(
    predictions,
    axis=1
)

print("\nCLASSIFICATION REPORT")

print(classification_report(

    test_labels,

    predicted_labels,

    labels=list(range(NUM_CLASSES)),

    target_names=class_names,

    zero_division=0

))

# ==========================================
# SAVE CLASS LABELS
# ==========================================

with open(CLASS_PATH, "w", encoding="utf-8") as file:

    json.dump(
        class_names,
        file,
        indent=4
    )

print("\nModel saved:", MODEL_PATH)

print("Class labels saved:", CLASS_PATH)

print("\nLEAF MODEL TRAINING COMPLETED")

print("=" * 60)
