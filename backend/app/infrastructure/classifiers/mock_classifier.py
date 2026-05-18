from app.domain.classification import ClassifyRequest, ClassificationResult
from app.infrastructure.classifiers.base_classifier import PetSoundClassifier


class MockClassifier(PetSoundClassifier):
    def classify(self, request: ClassifyRequest) -> ClassificationResult:
        if request.pet_type_hint == "dog":
            return ClassificationResult(
                detected_species="dog",
                sound_type="continuous_bark",
                emotion="alert",
                intent="alert",
                confidence=0.82,
            )
        if request.pet_type_hint == "cat":
            return ClassificationResult(
                detected_species="cat",
                sound_type="long_meow",
                emotion="attention_seeking",
                intent="attention_seeking",
                confidence=0.76,
            )
        return ClassificationResult(
            detected_species="unknown",
            sound_type="unknown",
            emotion="unknown",
            intent="unknown",
            confidence=0.45,
        )
