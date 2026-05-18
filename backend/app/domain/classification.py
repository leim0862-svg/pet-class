from typing import Any, Optional

from pydantic import BaseModel

from app.domain.enums import (
    CatSoundType,
    DogSoundType,
    Emotion,
    Intent,
    Species,
)


class ClassifyRequest(BaseModel):
    audio_path: str
    pet_type_hint: Optional[str] = None
    pet_profile: Optional[Any] = None
    scene_text: Optional[str] = None
    audio_info: Optional[Any] = None

    class Config:
        arbitrary_types_allowed = True


class ClassificationResult(BaseModel):
    detected_species: str
    sound_type: str
    emotion: str
    intent: str
    confidence: float
    raw_result: dict = {}

    @property
    def detected_species_label(self) -> str:
        return Species.get_label(self.detected_species)

    @property
    def sound_type_label(self) -> str:
        if self.detected_species == "dog":
            return DogSoundType.get_label(self.sound_type)
        elif self.detected_species == "cat":
            return CatSoundType.get_label(self.sound_type)
        return self.sound_type

    @property
    def emotion_label(self) -> str:
        return Emotion.get_label(self.emotion)

    @property
    def intent_label(self) -> str:
        return Intent.get_label(self.intent)

    @property
    def confidence_text(self) -> str:
        return f"{int(self.confidence * 100)}%"
