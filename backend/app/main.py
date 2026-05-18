from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

app = FastAPI(title="Pet Voice Translator", version="1.0.0")

# CORS middleware - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}


# Import and include routers
from app.api.analysis_api import router as analysis_router
from app.api.audio_api import router as audio_router
from app.api.feedback_api import router as feedback_router
from app.api.history_api import router as history_router
from app.api.pet_api import router as pet_router

app.include_router(analysis_router)
app.include_router(pet_router)
app.include_router(feedback_router)
app.include_router(history_router)
app.include_router(audio_router)
