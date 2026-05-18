from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.domain.entities import AnalysisResult


class AnalysisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, result: AnalysisResult) -> AnalysisResult:
        self.db.add(result)
        self.db.commit()
        self.db.refresh(result)
        return result

    def find_by_id(self, id: int) -> Optional[AnalysisResult]:
        return self.db.query(AnalysisResult).filter(AnalysisResult.id == id).first()

    def list_history(self, pet_id=None, limit=20, offset=0) -> dict:
        query = self.db.query(AnalysisResult)

        if pet_id is not None:
            query = query.filter(AnalysisResult.pet_id == pet_id)

        total = query.count()

        items = (
            query.order_by(
                AnalysisResult.created_at.desc(), AnalysisResult.id.desc()
            )
            .offset(offset)
            .limit(limit)
            .all()
        )

        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
        }
