from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# import prediction_router
from app.routes.prediction import router as prediction_router
from app.routes.history import router as history_router

# sql
from app.database.database import engine, Base
from app.models import detection_history

# create database tables
Base.metadata.create_all(bind=engine)

#create fastapi application
app = FastAPI(
    title="PlantCare AI API",
    description="AI-powered plant disease detection system",
    version="1.0.0",
    telemetry={"logs": False}
)

#allow react frontend to communicate with the api
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",
                   "http://127.0.0.1:5173"], #default dev server adress for vite (react for our puposes)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# register prediction routes
app.include_router(prediction_router, prefix="/api")

# register history routes
app.include_router(history_router, prefix="/api")

#main endpoint
@app.get("/")
def home():
    return{
        "message": "Welcome to PlantCare AI API",
        "status": "running"
    }

#health check endpoint
@app.get("/health")
def health_check():
    return{
        "status": "healthy",
        "application": "PlantCare AI"
    }