from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.detection_history import DetectionHistory

# creeate a router for history endpoints
router = APIRouter(tags=["History"])

@router.get("/history")
def get_history(db: Session = Depends(get_db)):
    """
    retrieve all previous plant disease detections
    """

    #retrieve all detections, newest first
    history = (
        db.query(DetectionHistory)
        .order_by(DetectionHistory.created_at.desc())
        .all()
    )

    # return the history records
    return [
        {
            "id": detection.id,
            "filename": detection.filename,
            "predicted_class": detection.predicted_class,
            "confidence": detection.confidence,
            "top_predictions": detection.top_predictions,
            "created_at": detection.created_at
        }
        for detection in history
    ]