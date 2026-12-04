import os
import json
import tensorflow as tf
import matplotlib.pyplot as plt

from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import(
    EarlyStopping,
    ReduceLROnPlateau,
    ModelCheckpoint
)


from sklearn.utils.class_weight import compute_class_weight
import numpy as np

# Configuration
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
INITIAL_EPOCHS = 15

DATASET_DIR = "dataset"
TRAIN_DIR = os.path.join(DATASET_DIR, "train")
VAL_DIR = os.path.join(DATASET_DIR, "validation")

MODEL_DIR = "models"
RESULTS_DIR = "results"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

SEED = 42

tf.random.set_seed(SEED)
np.random.seed(SEED)

# Load Dataset

print("\nloading trainig dataset")

train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=True,
    seed=SEED
)

print("\nLoading validation dataset")

val_ds = tf.keras.utils.image_dataset_from_directory(
    VAL_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=False
)

class_names = train_ds.class_names
NUM_CLASSES = len(class_names)

print("\nDetected classes :")
for index, name in enumerate(class_names):
    print(f"{index}: {name}")

print(f"\nNumber of classes: {NUM_CLASSES}")

# Calc class weights

print("\nCalculating class weights...")

class_counts = np.zeros(NUM_CLASSES, dtype=np.int64)

for _, labels in train_ds:
    class_counts += np.bincount(
        labels.numpy(),
        minlength=NUM_CLASSES
    )

class_weights_array = compute_class_weight(
    class_weight="balanced",
    classes=np.arange(NUM_CLASSES),
    y=np.repeat(np.arange(NUM_CLASSES), class_counts)
)

class_weights = {
    index: float(weight)
    for index, weight in enumerate(class_weights_array)
}

print("Class weights:")
for index, weight in class_weights.items():
    print(f"{class_names[index]}: {weight:.3f}")


# Optimize data loading

AUTOTUNE = tf.data.AUTOTUNE

train_ds = train_ds.prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.prefetch(buffer_size=AUTOTUNE)

# Data augmentation

data_augmentation = models.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.10),
    layers.RandomZoom(0.10),
], name="data_augmentation")

# load mobilenetv2

print("\nLoading MobileNetV2 pretrained model...")
base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

#Freeze thge pretained layers.
#initially train only our new classification head

base_model.trainable = False

# build complete model

inputs = layers.Input(shape=(224, 224, 3))

x = data_augmentation(inputs)

#mobilenetv2 expects pixel values in the range [-1, 1]
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)

x = base_model(x, training=False)

x = layers.GlobalAveragePooling2D()(x)

x = layers.Dropout(0.30)(x)

outputs = layers.Dense(
    NUM_CLASSES,
    activation="softmax"
)(x)

model = models.Model(inputs, outputs)

model.summary()

# Compile the model

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# configure callbacks

callbacks = [

    EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True
    ),

    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=1e-6
    ),

    ModelCheckpoint(
        filepath=os.path.join(
            MODEL_DIR,
            "best_tomato_model.keras"
        ),
        monitor="val_loss",
        save_best_only=True
    )
]

# Train the model

print("\n Starting model training...")

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=INITIAL_EPOCHS,
    class_weight=class_weights,
    callbacks=callbacks
)

# save the trained model

final_model_path = os.path.join(
    MODEL_DIR,
    "tomato_disease_model.keras"
)

model.save(final_model_path)

print(f"\nModel saved to {final_model_path}")

# Save class names

class_names_path = os.path.join(
    MODEL_DIR,
    "class_names.json"
)

with open(class_names_path, "w", encoding="utf-8") as file:
    json.dump(class_names, file, indent=4)

print(f"class names saved to: {class_names_path}")

# Plot training results
plt.figure(figsize=(12, 5))

#accuracy graph
plt.subplot(1, 2, 1)

plt.plot(history.history["accuracy"], label="Training Acuracy")
plt.plot(history.history["val_accuracy"], label="Validation Accuracy")

plt.title("Model Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()

# Loss graph
plt.subplot(1, 2, 2)

plt.plot(history.history["loss"], label="Training Loss")
plt.plot(history.history["val_loss"], label="Validation Loss")

plt.title("Model Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()

plt.tight_layout()

graph_path = os.path.join(
    RESULTS_DIR,
    "training_history.png"
)

plt.savefig(graph_path)
plt.close()

print(f"\nTraining graphs saved to: {graph_path}")

print("\nTraining completed successfully!")
