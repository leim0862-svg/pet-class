from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities import Feedback


class FeedbackRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, feedback: Feedback) -> Feedback:
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

    def find_by_analysis_id(self, analysis_id: int) -> Optional[Feedback]:
        return (
            self.db.query(Feedback)
            .filter(Feedback.analysis_result_id == analysis_id)
            .first()
        )

    def update(self, feedback_id: int, data: dict) -> Feedback:
        feedback = self.db.query(Feedback).filter(Feedback.id == feedback_id).first()
        if feedback is None:
            raise ValueError(f"Feedback with id {feedback_id} not found")
        for key, value in data.items():
            if value is not None:
                setattr(feedback, key, value)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback
