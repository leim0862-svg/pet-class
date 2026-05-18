import pytest

from app.domain.classification import ClassificationResult
from app.services.explanation_service import (
    RISK_NOTICE,
    ExplanationResult,
    TemplateExplanationService,
)


def _make_classification(
    intent="alert",
    detected_species="dog",
    sound_type="continuous_bark",
    emotion="alert",
    confidence=0.82,
) -> ClassificationResult:
    return ClassificationResult(
        detected_species=detected_species,
        sound_type=sound_type,
        emotion=emotion,
        intent=intent,
        confidence=confidence,
    )


class _FakePetProfile:
    def __init__(self, name="旺财"):
        self.name = name


class TestTemplateExplanationService:
    def setup_method(self):
        self.service = TemplateExplanationService()

    # -- Basic generation --

    def test_generate_alert_with_pet_profile(self):
        classification = _make_classification(intent="alert")
        pet = _FakePetProfile("旺财")
        result = self.service.generate(classification, pet_profile=pet)
        assert isinstance(result, ExplanationResult)
        assert "旺财" in result.summary
        assert "警戒" in result.summary
        assert len(result.possible_meanings) >= 2
        assert len(result.suggestions) >= 2
        assert result.risk_notice == RISK_NOTICE

    def test_generate_without_pet_profile_uses_default(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification)
        assert "它" in result.summary

    def test_generate_with_scene_text(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(
            classification, scene_text="门口有陌生人"
        )
        scene_found = any(
            "门口有陌生人" in m for m in result.possible_meanings
        )
        assert scene_found

    def test_generate_without_scene_text(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification)
        scene_found = any(
            "暂无场景信息" in m for m in result.possible_meanings
        )
        assert scene_found

    # -- All intent templates --

    @pytest.mark.parametrize(
        "intent,keyword",
        [
            ("alert", "警戒"),
            ("hungry", "吃东西"),
            ("attention_seeking", "求关注"),
            ("defensive", "防御"),
            ("anxious", "焦虑"),
            ("excited", "兴奋"),
            ("uncomfortable", "舒服"),
            ("unknown", "无法判断"),
        ],
    )
    def test_all_intent_templates(self, intent, keyword):
        classification = _make_classification(intent=intent)
        result = self.service.generate(
            classification, pet_profile=_FakePetProfile("小白")
        )
        assert "小白" in result.summary
        assert keyword in result.summary
        assert len(result.possible_meanings) >= 2
        assert len(result.suggestions) >= 2

    # -- Confidence text in meanings --

    def test_confidence_text_in_meanings(self):
        classification = _make_classification(confidence=0.72)
        result = self.service.generate(classification)
        found = any("72%" in m for m in result.possible_meanings)
        assert found

    # -- Sound type label in meanings --

    def test_sound_type_label_in_meanings(self):
        classification = _make_classification(
            detected_species="cat",
            sound_type="long_meow",
            intent="hungry",
        )
        result = self.service.generate(classification)
        found = any("拖长喵叫" in m for m in result.possible_meanings)
        assert found

    # -- Audio quality handling --

    def test_audio_quality_too_quiet_prefix(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification, audio_quality="too_quiet")
        assert result.summary.startswith("[注意：音频质量不佳")

    def test_audio_quality_noisy_prefix(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification, audio_quality="noisy")
        assert result.summary.startswith("[注意：音频质量不佳")

    def test_audio_quality_good_no_prefix(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification, audio_quality="good")
        assert not result.summary.startswith("[")

    # -- Pet name substitution in suggestions --

    def test_pet_name_in_suggestions(self):
        classification = _make_classification(intent="attention_seeking")
        pet = _FakePetProfile("咪咪")
        result = self.service.generate(classification, pet_profile=pet)
        found = any("咪咪" in s for s in result.suggestions)
        assert found

    # -- Unknown intent falls back gracefully --

    def test_unknown_intent_uses_unknown_template(self):
        classification = _make_classification(intent="unknown")
        result = self.service.generate(classification)
        assert "无法判断" in result.summary

    # -- Risk notice is always present --

    def test_risk_notice_present(self):
        classification = _make_classification(intent="alert")
        result = self.service.generate(classification)
        assert "不能替代兽医判断" in result.risk_notice
        assert "咨询专业兽医" in result.risk_notice
