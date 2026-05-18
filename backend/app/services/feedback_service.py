from fastapi import HTTPException

from app.domain.entities import Feedback
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.feedback_repository import FeedbackRepository


class FeedbackService:
    def __init__(
        self,
        feedback_repo: FeedbackRepository,
        analysis_repo: AnalysisRepository,
    ):
        self.feedback_repo = feedback_repo
        self.analysis_repo = analysis_repo

    def submit_feedback(self, request) -> dict:
        # 1. Check analysis_result exists
        analysis_result = self.analysis_repo.find_by_id(request.analysis_result_id)
        if analysis_result is None:
            raise HTTPException(
                status_code=404,
                detail=f"分析结果不存在(id={request.analysis_result_id})",
            )

        # 2. Check if feedback already exists
        existing = self.feedback_repo.find_by_analysis_id(request.analysis_result_id)

        if existing:
            # 3. Update existing feedback
            update_data = {
                "feedback_type": request.feedback_type,
                "corrected_species": request.corrected_species,
                "corrected_sound_type": request.corrected_sound_type,
                "corrected_intent": request.corrected_intent,
                "comment": request.comment,
            }
            updated = self.feedback_repo.update(existing.id, update_data)
            return {"id": updated.id, "message": "反馈已更新"}
        else:
            # 4. Create new feedback
            feedback = Feedback(
                analysis_result_id=request.analysis_result_id,
                feedback_type=request.feedback_type,
                corrected_species=request.corrected_species,
                corrected_sound_type=request.corrected_sound_type,
                corrected_intent=request.corrected_intent,
                comment=request.comment,
            )
            created = self.feedback_repo.create(feedback)
            return {"id": created.id, "message": "反馈已记录"}
