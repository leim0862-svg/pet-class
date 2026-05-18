from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.schemas import AnalysisResponse
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/api/v1", tags=["analysis"])


def get_analysis_service(db: Session = Depends(get_db)) -> AnalysisService:
    from app.config import settings
    from app.infrastructure.audio_preprocessor import AudioPreprocessor
    from app.infrastructure.audio_storage import AudioStorage
    from app.infrastructure.classifiers.classifier_factory import ClassifierFactory
    from app.repositories.analysis_repository import AnalysisRepository
    from app.repositories.audio_repository import AudioRepository
    from app.repositories.pet_repository import PetRepository
    from app.services.explanation_service import TemplateExplanationService

    audio_storage = AudioStorage(storage_path=settings.AUDIO_STORAGE_PATH)
    audio_preprocessor = AudioPreprocessor()
    classifier_factory = ClassifierFactory()
    explanation_service = TemplateExplanationService()
    audio_repo = AudioRepository(db)
    analysis_repo = AnalysisRepository(db)
    pet_repo = PetRepository(db)

    return AnalysisService(
        audio_storage=audio_storage,
        audio_preprocessor=audio_preprocessor,
        classifier_factory=classifier_factory,
        explanation_service=explanation_service,
        audio_repo=audio_repo,
        analysis_repo=analysis_repo,
        pet_repo=pet_repo,
        classifier_type=settings.CLASSIFIER_TYPE,
    )


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_audio(
    file: UploadFile = File(...),
    pet_id: Optional[int] = Form(None),
    pet_type_hint: Optional[str] = Form(None),
    scene_text: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    analysis_service: AnalysisService = Depends(get_analysis_service),
):
    result = await analysis_service.analyze(
        file=file,
        pet_id=pet_id,
        pet_type_hint=pet_type_hint,
        scene_text=scene_text,
    )
    return result
