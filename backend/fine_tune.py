import os
import json
import numpy as np
import tensorflow as tf

from tensorflow.keras import layers
from tensorflow.keras.callbacks import(
    EarlyStopping,
    ReduceLROnPlateau,
    ModelCheckpoint
)

# Configuration

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
FINE_TUNE_EPOCHS = 10

TRAIN_DIR = "dataset/train"
VAL_DIR = "dataset/validation"

MODEL_PATH = "models/best_tomato_model.keras"
FINETUNED_MODEL_PATH = "models/best_tomato_model_finetuned.keras"
CLASS_NAMES_PATH = "models/class_names.json"

SEED = 42   

tf.random.set_seed(SEED)
np.random.seed(SEED)

# load dataset

print("\nLoading training dataset...")

train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size = IMAGE_SIZE,
    batch_size = BATCH_SIZE,
    label_mode = "int",
    shuffle = True,
    seed = SEED
)

print("\nLoading validation dataset...")

val_ds = tf.keras.utils.image_dataset_from_directory(
    VAL_DIR,
    image_size = IMAGE_SIZE,
    batch_size = BATCH_SIZE,
    label_mode = "int",
    shuffle=False
)

# verify class names

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

if train_ds.class_names != class_names:
    raise ValueError("Training class names do not match saved class names!")

if val_ds.class_names != class_names:
    raise ValueError("Validation class names do not match saved class names!")

NUM_CLASSES = len(class_names)

print(f"\nNumber of classes : {NUM_CLASSES}")

# calculate class weights



print("\nCalculating class weights...")

class_counts = np.array([
    sum(
        os.path.basename(os.path.dirname(path)) == class_name
        for path in train_ds.file_paths
    )
    for class_name in class_names
])

if np.any(class_counts == 0):
    raise ValueError("At least one class has no training images!")

class_weights = {
    index: float(
        len(train_ds.file_paths) /
        (NUM_CLASSES * class_counts[index])
        )
        for index in range(NUM_CLASSES)
}

print("Class weights:")
for index, weight in class_weights.items():
    print(f"{class_names[index]}: {weight:.3f}")

# optimize data loading

AUTOTUNE = tf.data.AUTOTUNE

train_ds = train_ds.prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.prefetch(buffer_size=AUTOTUNE)

# load the previously trained model

print("\nLoading the best baseline model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Baseline model loaded successfully!")

# --unfreeze the last 30 mobilenetv2 layers--

print("\nPreparing MobileNetV2 for fine tuning...")

base_model = model.get_layer("mobilenetv2_1.00_224")

base_model.trainable = True

#keep the first layers frozen

for layer in base_model.layers[:-30]:
    layer.trainable = False

#train the last layers, but keep BatchNormalization frozen
for layer in base_model.layers[-30:]:
    if isinstance(layer, layers.BatchNormalization):
        layer.trainable = False
    else:
        layer.trainable = True

print("MobileNetV2 fine tuning configuration:")
print("Total base model layers: ", len(base_model.layers))
print("Trainable base model layers:",
      sum(layer.trainable for layer in base_model.layers))


# recompile the model

print("\nRecompiling model...")
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.00001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# configure callbacks

callbacks = [
    EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    ),

    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=1e-7
    ),

    ModelCheckpoint(
        filepath=FINETUNED_MODEL_PATH,
        monitor="val_loss",
        save_best_only=True
    )
]

# fine tune the model

print("\nStarting fine tuning...")
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=FINE_TUNE_EPOCHS,
    class_weight=class_weights,
    callbacks=callbacks
)

#save the final fine tuned model

FINAL_MODEL_PATH = "models/tomato_disease_model_finetuned.keras"

model.save(FINAL_MODEL_PATH)

print("\nFine tuned model saved to: ", FINAL_MODEL_PATH)
print("Best fine tuned chackpoint saved to: ", FINETUNED_MODEL_PATH)

print("\nFine tuning completed successfully")
