from abc import ABC, abstractmethod

from app.domain.classification import ClassifyRequest, ClassificationResult


class PetSoundClassifier(ABC):
    @abstractmethod
    def classify(self, request: ClassifyRequest) -> ClassificationResult:
        raise NotImplementedError
