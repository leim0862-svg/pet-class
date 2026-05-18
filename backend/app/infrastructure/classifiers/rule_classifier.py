from app.domain.audio_info import AudioInfo
from app.domain.classification import ClassifyRequest, ClassificationResult
from app.infrastructure.classifiers.base_classifier import PetSoundClassifier


class RuleClassifier(PetSoundClassifier):
    def classify(self, request: ClassifyRequest) -> ClassificationResult:
        audio_info: AudioInfo | None = request.audio_info
        scene_text = request.scene_text or ""
        pet_type = request.pet_type_hint

        # Audio quality checks first
        if audio_info and audio_info.audio_quality == "too_short":
            return ClassificationResult(
                detected_species="unknown",
                sound_type="unknown",
                emotion="unknown",
                intent="unknown",
                confidence=0.20,
            )
        if audio_info and audio_info.audio_quality == "too_quiet":
            return ClassificationResult(
                detected_species="unknown",
                sound_type="unknown",
                emotion="unknown",
                intent="unknown",
                confidence=0.30,
            )

        if not pet_type:
            return ClassificationResult(
                detected_species="unknown",
                sound_type="unknown",
                emotion="unknown",
                intent="unknown",
                confidence=0.40,
            )

        if pet_type == "dog":
            return self._classify_dog(audio_info, scene_text)
        if pet_type == "cat":
            return self._classify_cat(audio_info, scene_text)

        return ClassificationResult(
            detected_species="unknown",
            sound_type="unknown",
            emotion="unknown",
            intent="unknown",
            confidence=0.40,
        )

    def _classify_dog(
        self, audio_info: AudioInfo | None, scene_text: str
    ) -> ClassificationResult:
        duration = audio_info.duration_seconds if audio_info else 0
        energy_peak_count = audio_info.energy_peak_count if audio_info else 0

        # If audio_info energy_peak_count >= 3 -> continuous_bark / alert
        if energy_peak_count >= 3:
            return ClassificationResult(
                detected_species="dog",
                sound_type="continuous_bark",
                emotion="alert",
                intent="alert",
                confidence=0.68,
            )

        # Scene text triggers
        alert_keywords = ["门口", "陌生人", "楼道", "外面"]
        for kw in alert_keywords:
            if kw in scene_text:
                return ClassificationResult(
                    detected_species="dog",
                    sound_type="continuous_bark",
                    emotion="alert",
                    intent="alert",
                    confidence=0.72,
                )

        # If duration < 2 seconds -> short_bark / excited
        if duration < 2:
            return ClassificationResult(
                detected_species="dog",
                sound_type="short_bark",
                emotion="excited",
                intent="attention_seeking",
                confidence=0.62,
            )

        # Default
        return ClassificationResult(
            detected_species="dog",
            sound_type="unknown",
            emotion="unknown",
            intent="unknown",
            confidence=0.50,
        )

    def _classify_cat(
        self, audio_info: AudioInfo | None, scene_text: str
    ) -> ClassificationResult:
        duration = audio_info.duration_seconds if audio_info else 0

        # Scene text: food-related
        food_keywords = ["食盆", "吃", "饿", "饭"]
        for kw in food_keywords:
            if kw in scene_text:
                return ClassificationResult(
                    detected_species="cat",
                    sound_type="long_meow",
                    emotion="attention_seeking",
                    intent="hungry",
                    confidence=0.70,
                )

        # Scene text: defensive
        defensive_keywords = ["哈气", "害怕", "躲", "陌生"]
        for kw in defensive_keywords:
            if kw in scene_text:
                return ClassificationResult(
                    detected_species="cat",
                    sound_type="hiss",
                    emotion="defensive",
                    intent="defensive",
                    confidence=0.72,
                )

        # If duration > 2 seconds -> long_meow / attention_seeking
        if duration > 2:
            return ClassificationResult(
                detected_species="cat",
                sound_type="long_meow",
                emotion="attention_seeking",
                intent="attention_seeking",
                confidence=0.65,
            )

        # Default
        return ClassificationResult(
            detected_species="cat",
            sound_type="short_meow",
            emotion="attention_seeking",
            intent="attention_seeking",
            confidence=0.58,
        )
