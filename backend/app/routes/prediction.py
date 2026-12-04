from io import BytesIO

from fastapi import APIRouter, File, HTTPException, UploadFile, Depends
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.detection_history import DetectionHistory
from app.services.prediction_services import predict_image

# creatae a router for prediction endpoints
router = APIRouter(tags=["Prediction"])

# maximum accepted image size: 10MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024

@router.post("/predict")
def predict(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    receive a tomato leaf image and return the model prediction
    """

    # read the uploaded image
    image_bytes = file.file.read(MAX_IMAGE_SIZE + 1)

    # check the image size
    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image is too large. Maximum sizee is 10 MB"
        )

    # check that the uploaded file is a valid image
    try:
        image = Image.open(BytesIO(image_bytes))
        image.load()

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image. Please upload a valid image."
        )

    # make the prediction using the trained model
    try:
        result = predict_image(image)

    except Exception as error:
        print(f"Prediction error: {error}")
        raise HTTPException(
            status_code=500,
            detail="An error occured while analyzing the image."
        )

    try:
        history = DetectionHistory(
            filename = file.filename,
            predicted_class=result["predicted_class"],
            confidence=result["confidence"],
            top_predictions=result["top_predictions"]
        )

        db.add(history)
        db.commit()
        db.refresh(history)

    except Exception as error:
        db.rollback()
        print(f"Database error: {error}")
        raise HTTPException(
            status_code=500,
            detail="Failed to save the prediction"
        )

    # return the prediction to the frontend
    return{
        "filename": file.filename,
        **result
    }