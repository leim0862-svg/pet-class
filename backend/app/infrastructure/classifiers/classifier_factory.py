from app.infrastructure.classifiers.base_classifier import PetSoundClassifier
from app.infrastructure.classifiers.mock_classifier import MockClassifier
from app.infrastructure.classifiers.rule_classifier import RuleClassifier


class ClassifierFactory:
    @staticmethod
    def create(classifier_type: str) -> PetSoundClassifier:
        if classifier_type == "mock":
            return MockClassifier()
        if classifier_type == "rule":
            return RuleClassifier()
        raise ValueError(f"Unknown classifier type: {classifier_type}")
