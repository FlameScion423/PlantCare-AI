from pathlib import Path
import json

import numpy as np
import tensorflow as tf
from PIL import Image

# paths to the trained model and class names
BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "best_tomato_model_finetuned.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "class_names.json"

# model configuration
IMAGE_SIZE = (224, 224)

#these variables will hold the loaded model and class names
model = None
class_names = None

def load_prediction_model():
    """
    load the trained model and its class names
    the model is loaded only once
    """
    global model, class_names

    if model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"trained model not found: {MODEL_PATH}"
            )

        if not CLASS_NAMES_PATH.exists():
            raise FileNotFoundError(
                f"class names file not found: {CLASS_NAMES_PATH}"
            )

        model = tf.keras.models.load_model(MODEL_PATH)

        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)

        # support either a list or a dictionary containing the class names
        if isinstance(data, dict):
            class_names = data.get("class_names", data.get("classes"))
        else:
            class_names = data

        if not isinstance(class_names, list) or not class_names:
            raise ValueError("Invalid class names file.")

        print("PlantCare AI model loaded successfully")

    return model, class_names

def predict_image(image: Image.Image):
    """
    prepare an uploaded image and predict its tomato leaf class
    """

    # load the model if it has not been loaded already
    trained_model, labels = load_prediction_model()

    # convert image to rgb and resize it 224 x 224
    image = image.convert("RGB")
    image = image.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)

    # convert image to numpy array
    image_array = tf.keras.utils.img_to_array(image)

    # add batch dimension (224, 224, 3) -> (1, 224, 224, 3)
    image_array = np.expand_dims(image_array, axis=0)

    # get prediction probabilities for all 10 classes
    predictions = trained_model.predict(image_array, verbose=0)[0]

    # find the class with the highest probability
    predicted_index = int(np.argmax(predictions))

    # return the predicted class and confidence
    return {
        "predicted_class": labels[predicted_index],
        "confidence": float(predictions[predicted_index]),
        "top_predictions": [
            {
                "class_name": labels[int(index)],
                "confidence": float(predictions[int(index)])
            }
            for index in np.argsort(predictions)[::-1][:3]
        ]
    }

