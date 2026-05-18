from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# ---------- Request Models ----------


class CreatePetRequest(BaseModel):
    name: str
    pet_type: str
    breed: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    personality_tags: Optional[list[str]] = None
    common_behaviors: Optional[str] = None
    is_default: Optional[bool] = None


class UpdatePetRequest(BaseModel):
    name: Optional[str] = None
    pet_type: Optional[str] = None
    breed: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    personality_tags: Optional[list[str]] = None
    common_behaviors: Optional[str] = None
    is_default: Optional[bool] = None


class FeedbackRequest(BaseModel):
    analysis_result_id: int
    feedback_type: str
    corrected_species: Optional[str] = None
    corrected_sound_type: Optional[str] = None
    corrected_intent: Optional[str] = None
    comment: Optional[str] = None


# ---------- Response Models ----------


class PetResponse(BaseModel):
    id: int
    name: str
    pet_type: str
    breed: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    personality_tags: Optional[list[str]] = None
    common_behaviors: Optional[str] = None
    is_default: Optional[bool] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AnalysisResponse(BaseModel):
    analysis_id: int
    audio_record_id: int
    detected_species: Optional[str] = None
    detected_species_label: Optional[str] = None
    sound_type: Optional[str] = None
    sound_type_label: Optional[str] = None
    emotion: Optional[str] = None
    emotion_label: Optional[str] = None
    intent: Optional[str] = None
    intent_label: Optional[str] = None
    confidence: Optional[float] = None
    confidence_text: Optional[str] = None
    audio_quality: Optional[str] = None
    summary: Optional[str] = None
    possible_meanings: Optional[list[str]] = None
    suggestions: Optional[list[str]] = None
    risk_notice: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FeedbackResponse(BaseModel):
    id: int
    message: str


class HistoryItem(BaseModel):
    analysis_id: int
    pet_name: Optional[str] = None
    detected_species_label: Optional[str] = None
    sound_type_label: Optional[str] = None
    intent_label: Optional[str] = None
    confidence: Optional[float] = None
    confidence_text: Optional[str] = None
    has_feedback: Optional[bool] = None
    created_at: Optional[datetime] = None


class HistoryDetail(BaseModel):
    analysis_id: int
    audio_record_id: int
    pet_id: Optional[int] = None
    pet_name: Optional[str] = None
    detected_species: Optional[str] = None
    detected_species_label: Optional[str] = None
    sound_type: Optional[str] = None
    sound_type_label: Optional[str] = None
    emotion: Optional[str] = None
    emotion_label: Optional[str] = None
    intent: Optional[str] = None
    intent_label: Optional[str] = None
    confidence: Optional[float] = None
    confidence_text: Optional[str] = None
    audio_quality: Optional[str] = None
    summary: Optional[str] = None
    possible_meanings: Optional[list[str]] = None
    suggestions: Optional[list[str]] = None
    risk_notice: Optional[str] = None
    scene_text: Optional[str] = None
    # Audio info
    sample_rate: Optional[int] = None
    duration_seconds: Optional[float] = None
    original_filename: Optional[str] = None
    # Feedback info
    feedback_type: Optional[str] = None
    corrected_species: Optional[str] = None
    corrected_sound_type: Optional[str] = None
    corrected_intent: Optional[str] = None
    feedback_comment: Optional[str] = None
    created_at: Optional[datetime] = None


class HistoryPage(BaseModel):
    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class AudioInfoResponse(BaseModel):
    sample_rate: Optional[int] = None
    duration_seconds: Optional[float] = None
    audio_quality: Optional[str] = None
