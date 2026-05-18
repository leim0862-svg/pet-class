import json
import os
from typing import Optional

from fastapi import HTTPException, UploadFile

from app.domain.audio_info import AudioInfo
from app.domain.classification import ClassifyRequest, ClassificationResult
from app.domain.entities import AnalysisResult, AudioRecord, Pet
from app.domain.enums import (
    AudioQuality,
    Emotion,
    Intent,
    Species,
)
from app.infrastructure.audio_preprocessor import AudioPreprocessor
from app.infrastructure.audio_storage import AudioStorage
from app.infrastructure.classifiers.classifier_factory import ClassifierFactory
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.audio_repository import AudioRepository
from app.repositories.pet_repository import PetRepository
from app.services.explanation_service import TemplateExplanationService

ALLOWED_EXTENSIONS = {"wav", "mp3", "m4a", "webm", "ogg"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB


def validate_audio_format(file_ext: str):
    if file_ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的音频格式: .{file_ext}，支持的格式: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )


def validate_file_size(file_size: int):
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制(最大 {MAX_FILE_SIZE // (1024*1024)}MB)",
        )


def validate_audio_quality(audio_info: AudioInfo):
    if audio_info.audio_quality == "too_short":
        raise HTTPException(
            status_code=400,
            detail=f"音频时长过短({audio_info.duration_seconds:.1f}秒)，建议录制1-30秒的音频",
        )
    if audio_info.audio_quality == "too_long":
        raise HTTPException(
            status_code=400,
            detail=f"音频时长过长({audio_info.duration_seconds:.1f}秒)，建议录制1-30秒的音频",
        )


class AnalysisService:
    def __init__(
        self,
        audio_storage: AudioStorage,
        audio_preprocessor: AudioPreprocessor,
        classifier_factory: ClassifierFactory,
        explanation_service: TemplateExplanationService,
        audio_repo: AudioRepository,
        analysis_repo: AnalysisRepository,
        pet_repo: PetRepository,
        classifier_type: str = "mock",
    ):
        self.audio_storage = audio_storage
        self.audio_preprocessor = audio_preprocessor
        self.classifier_factory = classifier_factory
        self.explanation_service = explanation_service
        self.audio_repo = audio_repo
        self.analysis_repo = analysis_repo
        self.pet_repo = pet_repo
        self.classifier_type = classifier_type

    async def analyze(
        self,
        file: UploadFile,
        pet_id: Optional[int],
        pet_type_hint: Optional[str],
        scene_text: Optional[str],
    ) -> dict:
        # 1. Get file info
        original_filename = file.filename or "unknown"
        file_ext = original_filename.rsplit(".", 1)[-1] if "." in original_filename else ""
        file_content = await file.read()
        file_size = len(file_content)

        # 2. Validate format and size
        validate_audio_format(file_ext)
        validate_file_size(file_size)

        # 3. Save audio file via AudioStorage
        save_result = self.audio_storage.save(
            file_content=file_content,
            file_ext=file_ext,
            original_filename=original_filename,
        )

        # 4. Create AudioRecord in DB
        audio_record = AudioRecord(
            file_path=save_result["file_path"],
            original_filename=original_filename,
            file_ext=file_ext,
            file_size=file_size,
            scene_text=scene_text,
        )
        audio_record = self.audio_repo.create(audio_record)

        # 5. Preprocess audio
        try:
            audio_info = self.audio_preprocessor.inspect(save_result["file_path"])
        except Exception:
            audio_info = AudioInfo(
                sample_rate=16000,
                duration_seconds=0,
                rms_energy=0,
                zero_crossing_rate=0,
                audio_quality="good",
            )

        # 6. Validate duration and volume
        validate_audio_quality(audio_info)

        # Update audio record with processed info
        audio_record.duration_seconds = audio_info.duration_seconds
        audio_record.sample_rate = audio_info.sample_rate
        audio_record.audio_quality = audio_info.audio_quality
        self.audio_repo.db.commit()
        self.audio_repo.db.refresh(audio_record)

        # 7. Load pet profile if pet_id provided
        pet_profile: Optional[Pet] = None
        if pet_id is not None:
            pet_profile = self.pet_repo.find_by_id(pet_id)
            if pet_profile is None:
                raise HTTPException(status_code=404, detail=f"宠物不存在(id={pet_id})")
            audio_record.pet_id = pet_id
            self.audio_repo.db.commit()

        # 8. Determine pet_type_hint
        effective_pet_type = pet_type_hint
        if pet_profile and not effective_pet_type:
            effective_pet_type = pet_profile.pet_type

        # 9. Create ClassifyRequest
        classify_request = ClassifyRequest(
            audio_path=save_result["file_path"],
            pet_type_hint=effective_pet_type,
            pet_profile=pet_profile,
            scene_text=scene_text,
            audio_info=audio_info,
        )

        # 10. Get classifier
        classifier = self.classifier_factory.create(self.classifier_type)

        # 11. Classify
        classification: ClassificationResult = classifier.classify(classify_request)

        # 12. Generate explanation
        explanation = self.explanation_service.generate(
            classification=classification,
            pet_profile=pet_profile,
            scene_text=scene_text,
            audio_quality=audio_info.audio_quality,
        )

        # 13. Save AnalysisResult in DB
        analysis_result = AnalysisResult(
            audio_record_id=audio_record.id,
            pet_id=pet_id,
            detected_species=classification.detected_species,
            sound_type=classification.sound_type,
            emotion=classification.emotion,
            intent=classification.intent,
            confidence=classification.confidence,
            audio_quality=audio_info.audio_quality,
            summary=explanation.summary,
            possible_meanings=json.dumps(
                explanation.possible_meanings, ensure_ascii=False
            ),
            suggestions=json.dumps(explanation.suggestions, ensure_ascii=False),
            risk_notice=explanation.risk_notice,
            raw_result=json.dumps(classification.raw_result, ensure_ascii=False),
        )
        analysis_result = self.analysis_repo.create(analysis_result)

        # 14. Build and return response dict
        return self._build_response(analysis_result, classification)

    def _build_response(
        self, analysis_result: AnalysisResult, classification: ClassificationResult
    ) -> dict:
        possible_meanings = []
        if analysis_result.possible_meanings:
            try:
                possible_meanings = json.loads(analysis_result.possible_meanings)
            except (json.JSONDecodeError, TypeError):
                possible_meanings = []

        suggestions = []
        if analysis_result.suggestions:
            try:
                suggestions = json.loads(analysis_result.suggestions)
            except (json.JSONDecodeError, TypeError):
                suggestions = []

        return {
            "analysis_id": analysis_result.id,
            "audio_record_id": analysis_result.audio_record_id,
            "detected_species": analysis_result.detected_species,
            "detected_species_label": Species.get_label(
                analysis_result.detected_species or ""
            ),
            "sound_type": analysis_result.sound_type,
            "sound_type_label": classification.sound_type_label,
            "emotion": analysis_result.emotion,
            "emotion_label": Emotion.get_label(analysis_result.emotion or ""),
            "intent": analysis_result.intent,
            "intent_label": Intent.get_label(analysis_result.intent or ""),
            "confidence": analysis_result.confidence,
            "confidence_text": classification.confidence_text,
            "audio_quality": analysis_result.audio_quality,
            "summary": analysis_result.summary,
            "possible_meanings": possible_meanings,
            "suggestions": suggestions,
            "risk_notice": analysis_result.risk_notice,
            "created_at": analysis_result.created_at,
        }
