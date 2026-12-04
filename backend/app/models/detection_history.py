from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func

from app.database.database import Base

class DetectionHistory(Base):
    __tablename__ = "detection_history"

    # unique ID for every detection
    id = Column(Integer, primary_key=True, index=True)

    # uploaded image filename
    filename = Column(String(255), nullable=False)

    # predicted disease or healthy condition
    predicted_class = Column(String(255), nullable=False)

    # model confidence score
    confidence = Column(Float, nullable=False)

    # store the three best predictions
    top_predictions = Column(JSON, nullable=False)

    # automatically record the analysis date and time
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )