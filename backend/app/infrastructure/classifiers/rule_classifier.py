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

        # Infer species if not provided
        if not pet_type:
            pet_type = self._infer_species(audio_info)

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

    def _infer_species(self, audio_info: AudioInfo | None) -> str | None:
        """Attempt to infer cat vs dog from audio features.

        Heuristics based on acoustic differences:
        - Dogs: lower pitch (100-400Hz), bursty energy (barking), higher energy variability
        - Cats: higher pitch (300-1200Hz), more tonal (meowing), lower energy variability
        - Spectral centroid: dogs tend lower, cats tend higher
        """
        if audio_info is None:
            return None

        pitch = audio_info.pitch_fundamental
        centroid = audio_info.spectral_centroid
        variability = audio_info.energy_variability

        # If we couldn't extract pitch, fall back to spectral centroid
        if pitch <= 0 and centroid <= 0:
            return None

        score = 0.0  # positive = dog, negative = cat

        # Pitch-based scoring
        if pitch > 0:
            if pitch < 300:
                score += 2.0  # Low pitch strongly suggests dog
            elif pitch < 500:
                score += 1.0  # Mid-range, slight dog lean
            elif pitch < 800:
                score -= 1.0  # Higher range, slight cat lean
            else:
                score -= 2.0  # High pitch strongly suggests cat

        # Spectral centroid scoring
        if centroid > 0:
            if centroid < 1500:
                score += 1.0
            elif centroid > 2500:
                score -= 1.0

        # Energy variability: dogs bark in bursts, cats meow more steadily
        if variability > 2.0:
            score += 1.5
        elif variability > 1.0:
            score += 0.5
        elif variability < 0.3:
            score -= 0.5

        if score > 0.5:
            return "dog"
        if score < -0.5:
            return "cat"

        return None

    def _classify_dog(
        self, audio_info: AudioInfo | None, scene_text: str
    ) -> ClassificationResult:
        duration = audio_info.duration_seconds if audio_info else 0
        energy_peak_count = audio_info.energy_peak_count if audio_info else 0
        variability = audio_info.energy_variability if audio_info else 0

        # High energy bursts → continuous barking (alert or anxious)
        if energy_peak_count >= 3 and variability > 1.0:
            return ClassificationResult(
                detected_species="dog",
                sound_type="continuous_bark",
                emotion="alert",
                intent="alert",
                confidence=0.72,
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
                    confidence=0.78,
                )

        food_keywords = ["食盆", "吃", "饿", "饭", "零食"]
        for kw in food_keywords:
            if kw in scene_text:
                return ClassificationResult(
                    detected_species="dog",
                    sound_type="short_bark",
                    emotion="hungry",
                    intent="hungry",
                    confidence=0.70,
                )

        # Short sound with moderate energy → short bark (excited or attention)
        if duration < 2:
            return ClassificationResult(
                detected_species="dog",
                sound_type="short_bark",
                emotion="excited",
                intent="attention_seeking",
                confidence=0.65,
            )

        # Long duration with moderate energy → whining or howling
        if duration > 3 and variability < 1.0:
            return ClassificationResult(
                detected_species="dog",
                sound_type="whine",
                emotion="anxious",
                intent="anxious",
                confidence=0.60,
            )

        # High energy peaks but not bursty → single bark
        if energy_peak_count >= 1:
            return ClassificationResult(
                detected_species="dog",
                sound_type="short_bark",
                emotion="excited",
                intent="attention_seeking",
                confidence=0.58,
            )

        # Default: give a reasonable guess rather than "unknown"
        return ClassificationResult(
            detected_species="dog",
            sound_type="short_bark",
            emotion="attention_seeking",
            intent="attention_seeking",
            confidence=0.50,
        )

    def _classify_cat(
        self, audio_info: AudioInfo | None, scene_text: str
    ) -> ClassificationResult:
        duration = audio_info.duration_seconds if audio_info else 0
        variability = audio_info.energy_variability if audio_info else 0

        # Scene text: food-related
        food_keywords = ["食盆", "吃", "饿", "饭", "零食"]
        for kw in food_keywords:
            if kw in scene_text:
                return ClassificationResult(
                    detected_species="cat",
                    sound_type="long_meow",
                    emotion="attention_seeking",
                    intent="hungry",
                    confidence=0.75,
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
                    confidence=0.75,
                )

        # Low energy variability + short → purr
        if variability < 0.3 and duration > 1:
            return ClassificationResult(
                detected_species="cat",
                sound_type="purr",
                emotion="relaxed",
                intent="relaxed",
                confidence=0.55,
            )

        # If duration > 2 seconds → long meow
        if duration > 2:
            return ClassificationResult(
                detected_species="cat",
                sound_type="long_meow",
                emotion="attention_seeking",
                intent="attention_seeking",
                confidence=0.65,
            )

        # Short sound → short meow
        return ClassificationResult(
            detected_species="cat",
            sound_type="short_meow",
            emotion="attention_seeking",
            intent="attention_seeking",
            confidence=0.58,
        )
