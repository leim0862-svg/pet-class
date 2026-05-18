from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.schemas import FeedbackRequest, FeedbackResponse
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.feedback_repository import FeedbackRepository
from app.services.feedback_service import FeedbackService

router = APIRouter(prefix="/api/v1", tags=["feedback"])


def get_feedback_service(db: Session = Depends(get_db)) -> FeedbackService:
    feedback_repo = FeedbackRepository(db)
    analysis_repo = AnalysisRepository(db)
    return FeedbackService(
        feedback_repo=feedback_repo,
        analysis_repo=analysis_repo,
    )


@router.post("/feedbacks", response_model=FeedbackResponse)
def submit_feedback(
    request: FeedbackRequest,
    service: FeedbackService = Depends(get_feedback_service),
):
    return service.submit_feedback(request)
