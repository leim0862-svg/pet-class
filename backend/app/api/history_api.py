import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.enums import Emotion, Intent, Species
from app.domain.schemas import HistoryDetail, HistoryItem, HistoryPage
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.feedback_repository import FeedbackRepository

router = APIRouter(prefix="/api/v1/history", tags=["history"])


def _get_sound_type_label(detected_species: Optional[str], sound_type: Optional[str]) -> str:
    from app.domain.enums import CatSoundType, DogSoundType

    if detected_species == "dog":
        return DogSoundType.get_label(sound_type or "")
    elif detected_species == "cat":
        return CatSoundType.get_label(sound_type or "")
    return sound_type or ""


def _parse_json_field(value: Optional[str]) -> list:
    if not value:
        return []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []


@router.get("", response_model=HistoryPage)
def list_history(
    pet_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    repo = AnalysisRepository(db)
    feedback_repo = FeedbackRepository(db)
    result = repo.list_history(pet_id=pet_id, limit=limit, offset=offset)

    items = []
    for analysis in result["items"]:
        pet_name = None
        if analysis.pet:
            pet_name = analysis.pet.name

        feedback = feedback_repo.find_by_analysis_id(analysis.id)

        items.append(
            HistoryItem(
                analysis_id=analysis.id,
                pet_name=pet_name,
                detected_species_label=Species.get_label(
                    analysis.detected_species or ""
                ),
                sound_type_label=_get_sound_type_label(
                    analysis.detected_species, analysis.sound_type
                ),
                intent_label=Intent.get_label(analysis.intent or ""),
                confidence=analysis.confidence,
                confidence_text=(
                    f"{int(analysis.confidence * 100)}%"
                    if analysis.confidence is not None
                    else None
                ),
                has_feedback=feedback is not None,
                created_at=analysis.created_at,
            )
        )

    return HistoryPage(
        items=items,
        total=result["total"],
        limit=result["limit"],
        offset=result["offset"],
    )


@router.get("/{analysis_id}", response_model=HistoryDetail)
def get_history_detail(analysis_id: int, db: Session = Depends(get_db)):
    repo = AnalysisRepository(db)
    feedback_repo = FeedbackRepository(db)

    analysis = repo.find_by_id(analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail=f"分析结果不存在(id={analysis_id})")

    pet_name = None
    if analysis.pet:
        pet_name = analysis.pet.name

    audio_record = analysis.audio_record
    feedback = feedback_repo.find_by_analysis_id(analysis_id)

    return HistoryDetail(
        analysis_id=analysis.id,
        audio_record_id=analysis.audio_record_id,
        pet_id=analysis.pet_id,
        pet_name=pet_name,
        detected_species=analysis.detected_species,
        detected_species_label=Species.get_label(analysis.detected_species or ""),
        sound_type=analysis.sound_type,
        sound_type_label=_get_sound_type_label(
            analysis.detected_species, analysis.sound_type
        ),
        emotion=analysis.emotion,
        emotion_label=Emotion.get_label(analysis.emotion or ""),
        intent=analysis.intent,
        intent_label=Intent.get_label(analysis.intent or ""),
        confidence=analysis.confidence,
        confidence_text=(
            f"{int(analysis.confidence * 100)}%"
            if analysis.confidence is not None
            else None
        ),
        audio_quality=analysis.audio_quality,
        summary=analysis.summary,
        possible_meanings=_parse_json_field(analysis.possible_meanings),
        suggestions=_parse_json_field(analysis.suggestions),
        risk_notice=analysis.risk_notice,
        scene_text=audio_record.scene_text if audio_record else None,
        sample_rate=audio_record.sample_rate if audio_record else None,
        duration_seconds=audio_record.duration_seconds if audio_record else None,
        original_filename=audio_record.original_filename if audio_record else None,
        feedback_type=feedback.feedback_type if feedback else None,
        corrected_species=feedback.corrected_species if feedback else None,
        corrected_sound_type=feedback.corrected_sound_type if feedback else None,
        corrected_intent=feedback.corrected_intent if feedback else None,
        feedback_comment=feedback.comment if feedback else None,
        created_at=analysis.created_at,
    )
