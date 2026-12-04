import os
import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import(
    classification_report,
    confusion_matrix,
    accuracy_score
)

# configuration
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16

TEST_DIR = "dataset/test"
MODEL_PATH = "models/best_tomato_model_finetuned.keras"
CLASS_NAMES_PATH = "models/class_names.json"
RESULTS_DIR = "results"

os.makedirs(RESULTS_DIR, exist_ok=True)

# load class names
with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

print("classes loaded:")
for index, name in enumerate(class_names):
    print(f"{index}: {name}")

#load test dataset
print("\nloading official test dataset...")

test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=False
)

if test_ds.class_names != class_names:
    raise ValueError(
        "test class order does not match the saved class names:!"
    )

print(f"\nNumber of test images : {len(test_ds.file_paths)}")

# load best trained model

print("\nLoading best trained model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully")

# evaluate model

print("\n evaluating model on test dataset...")

test_loss, test_accuracy = model.evaluate(test_ds)

print(f"\nTest loss: {test_loss:.4f}")
print(f"Test accuracy: {test_accuracy * 100:.2f}%")

# generate predictions

print("\nGenerating predictions...")

predictions = model.predict(test_ds)

y_pred = np.argmax(predictions, axis=-1)

y_true = np.concatenate([
    labels.numpy()
    for _, labels in test_ds
])

accuracy = accuracy_score(y_true, y_pred)

print(f"\nCalculated test accuracy: {accuracy * 100:.2f}%")

#classification report

report = classification_report(
    y_true,
    y_pred,
    labels=np.arange(len(class_names)),
    target_names=class_names,
    zero_division=0
)

print("\nClassification Report:")
print(report)

report_path = os.path.join(
    RESULTS_DIR,
    "classification_report_finetuned.txt"
)

with open(report_path, "w", encoding="utf-8") as file:
    file.write(report)

print(f"Report saved to: {report_path}")

# confusion matrix

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=np.arange(len(class_names))
)

plt.figure(figsize=(14, 11))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.title("PlantCare AI - Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("Actual Class")

plt.xticks(rotation=90)
plt.yticks(rotation=0)

plt.tight_layout()

confusion_path = os.path.join(
    RESULTS_DIR,
    "confusion_matrix_finetuned.png"
)

plt.savefig(confusion_path, dpi=300)
plt.close()

print(f"Confusion matrix saved to: {confusion_path}")

print("\nModel evaluation completed successfully!")