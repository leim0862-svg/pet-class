import pytest

from app.domain.audio_info import AudioInfo
from app.domain.classification import ClassifyRequest, ClassificationResult
from app.infrastructure.classifiers.classifier_factory import ClassifierFactory
from app.infrastructure.classifiers.mock_classifier import MockClassifier
from app.infrastructure.classifiers.rule_classifier import RuleClassifier


# ============================================================
# MockClassifier tests
# ============================================================


class TestMockClassifier:
    def setup_method(self):
        self.classifier = MockClassifier()

    def test_classify_dog(self):
        req = ClassifyRequest(audio_path="/tmp/test.wav", pet_type_hint="dog")
        result = self.classifier.classify(req)
        assert isinstance(result, ClassificationResult)
        assert result.detected_species == "dog"
        assert result.sound_type == "continuous_bark"
        assert result.emotion == "alert"
        assert result.intent == "alert"
        assert result.confidence == pytest.approx(0.82)

    def test_classify_cat(self):
        req = ClassifyRequest(audio_path="/tmp/test.wav", pet_type_hint="cat")
        result = self.classifier.classify(req)
        assert result.detected_species == "cat"
        assert result.sound_type == "long_meow"
        assert result.emotion == "attention_seeking"
        assert result.intent == "attention_seeking"
        assert result.confidence == pytest.approx(0.76)

    def test_classify_unknown(self):
        req = ClassifyRequest(audio_path="/tmp/test.wav")
        result = self.classifier.classify(req)
        assert result.detected_species == "unknown"
        assert result.sound_type == "unknown"
        assert result.emotion == "unknown"
        assert result.intent == "unknown"
        assert result.confidence == pytest.approx(0.45)


# ============================================================
# RuleClassifier tests
# ============================================================


class TestRuleClassifier:
    def setup_method(self):
        self.classifier = RuleClassifier()

    # -- Audio quality checks --

    def test_too_short_returns_unknown(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=0.3,
            rms_energy=0.01,
            zero_crossing_rate=0.1,
            audio_quality="too_short",
            energy_peak_count=0,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="dog",
            audio_info=audio,
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "unknown"
        assert result.confidence == pytest.approx(0.20)

    def test_too_quiet_returns_unknown(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=2.0,
            rms_energy=0.001,
            zero_crossing_rate=0.05,
            audio_quality="too_quiet",
            energy_peak_count=0,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="dog",
            audio_info=audio,
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "unknown"
        assert result.confidence == pytest.approx(0.30)

    def test_no_pet_type_hint_infers_from_audio(self):
        # Without pet_type_hint and no clear audio features → unknown
        req = ClassifyRequest(audio_path="/tmp/test.wav")
        result = self.classifier.classify(req)
        assert result.detected_species == "unknown"
        assert result.confidence == pytest.approx(0.40)

    def test_no_pet_type_inferred_dog_from_pitch(self):
        # Low pitch → should infer dog
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.05,
            zero_crossing_rate=0.2,
            audio_quality="good",
            energy_peak_count=2,
            spectral_centroid=1000,
            pitch_fundamental=200,
            energy_variability=0.5,
        )
        req = ClassifyRequest(audio_path="/tmp/test.wav", audio_info=audio)
        result = self.classifier.classify(req)
        assert result.detected_species == "dog"

    def test_no_pet_type_inferred_cat_from_pitch(self):
        # High pitch → should infer cat
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.04,
            zero_crossing_rate=0.15,
            audio_quality="good",
            energy_peak_count=0,
            spectral_centroid=3000,
            pitch_fundamental=900,
            energy_variability=0.2,
        )
        req = ClassifyRequest(audio_path="/tmp/test.wav", audio_info=audio)
        result = self.classifier.classify(req)
        assert result.detected_species == "cat"

    # -- Dog rules --

    def test_dog_energy_peak_count_ge3(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.05,
            zero_crossing_rate=0.2,
            audio_quality="good",
            energy_peak_count=4,
            energy_variability=1.5,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="dog",
            audio_info=audio,
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "dog"
        assert result.sound_type == "continuous_bark"
        assert result.emotion == "alert"
        assert result.intent == "alert"
        assert result.confidence == pytest.approx(0.72)

    def test_dog_short_duration(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=1.0,
            rms_energy=0.05,
            zero_crossing_rate=0.2,
            audio_quality="good",
            energy_peak_count=1,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="dog",
            audio_info=audio,
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "dog"
        assert result.sound_type == "short_bark"
        assert result.emotion == "excited"
        assert result.intent == "attention_seeking"
        assert result.confidence == pytest.approx(0.65)

    def test_dog_scene_text_alert_keywords(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.05,
            zero_crossing_rate=0.2,
            audio_quality="good",
            energy_peak_count=1,
        )
        for keyword in ["门口", "陌生人", "楼道", "外面"]:
            req = ClassifyRequest(
                audio_path="/tmp/test.wav",
                pet_type_hint="dog",
                audio_info=audio,
                scene_text=f"好像有{keyword}的声音",
            )
            result = self.classifier.classify(req)
            assert result.detected_species == "dog"
            assert result.sound_type == "continuous_bark"
            assert result.intent == "alert"
            assert result.confidence == pytest.approx(0.78)

    def test_dog_default(self):
        # 3s duration, 1 energy peak, no special scene text
        # Falls through to energy_peak_count >= 1 → short_bark
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.05,
            zero_crossing_rate=0.2,
            audio_quality="good",
            energy_peak_count=1,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="dog",
            audio_info=audio,
            scene_text="普通场景",
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "dog"
        assert result.sound_type == "short_bark"
        assert result.confidence == pytest.approx(0.58)

    # -- Cat rules --

    def test_cat_food_keywords(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=1.5,
            rms_energy=0.04,
            zero_crossing_rate=0.15,
            audio_quality="good",
            energy_peak_count=0,
        )
        for keyword in ["食盆", "吃", "饿", "饭", "零食"]:
            req = ClassifyRequest(
                audio_path="/tmp/test.wav",
                pet_type_hint="cat",
                audio_info=audio,
                scene_text=f"猫咪看着{keyword}",
            )
            result = self.classifier.classify(req)
            assert result.detected_species == "cat"
            assert result.sound_type == "long_meow"
            assert result.emotion == "attention_seeking"
            assert result.intent == "hungry"
            assert result.confidence == pytest.approx(0.75)

    def test_cat_defensive_keywords(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=1.5,
            rms_energy=0.04,
            zero_crossing_rate=0.15,
            audio_quality="good",
            energy_peak_count=0,
        )
        for keyword in ["哈气", "害怕", "躲", "陌生"]:
            req = ClassifyRequest(
                audio_path="/tmp/test.wav",
                pet_type_hint="cat",
                audio_info=audio,
                scene_text=f"猫咪{keyword}了",
            )
            result = self.classifier.classify(req)
            assert result.detected_species == "cat"
            assert result.sound_type == "hiss"
            assert result.emotion == "defensive"
            assert result.intent == "defensive"
            assert result.confidence == pytest.approx(0.75)

    def test_cat_long_duration(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=3.0,
            rms_energy=0.04,
            zero_crossing_rate=0.15,
            audio_quality="good",
            energy_peak_count=0,
            energy_variability=0.5,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="cat",
            audio_info=audio,
            scene_text="客厅",
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "cat"
        assert result.sound_type == "long_meow"
        assert result.emotion == "attention_seeking"
        assert result.intent == "attention_seeking"
        assert result.confidence == pytest.approx(0.65)

    def test_cat_default(self):
        audio = AudioInfo(
            sample_rate=44100,
            duration_seconds=1.0,
            rms_energy=0.04,
            zero_crossing_rate=0.15,
            audio_quality="good",
            energy_peak_count=0,
        )
        req = ClassifyRequest(
            audio_path="/tmp/test.wav",
            pet_type_hint="cat",
            audio_info=audio,
            scene_text="普通场景",
        )
        result = self.classifier.classify(req)
        assert result.detected_species == "cat"
        assert result.sound_type == "short_meow"
        assert result.emotion == "attention_seeking"
        assert result.intent == "attention_seeking"
        assert result.confidence == pytest.approx(0.58)


# ============================================================
# ClassifierFactory tests
# ============================================================


class TestClassifierFactory:
    def test_create_mock(self):
        clf = ClassifierFactory.create("mock")
        assert isinstance(clf, MockClassifier)

    def test_create_rule(self):
        clf = ClassifierFactory.create("rule")
        assert isinstance(clf, RuleClassifier)

    def test_create_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown classifier type"):
            ClassifierFactory.create("nonexistent")


# ============================================================
# ClassificationResult label property tests
# ============================================================


class TestClassificationResultLabels:
    def test_dog_sound_type_label(self):
        result = ClassificationResult(
            detected_species="dog",
            sound_type="continuous_bark",
            emotion="alert",
            intent="alert",
            confidence=0.82,
        )
        assert result.sound_type_label == "连续吠叫"
        assert result.detected_species_label == "狗"
        assert result.emotion_label == "可能在警戒"
        assert result.intent_label == "可能在警戒"
        assert result.confidence_text == "82%"

    def test_cat_sound_type_label(self):
        result = ClassificationResult(
            detected_species="cat",
            sound_type="long_meow",
            emotion="attention_seeking",
            intent="hungry",
            confidence=0.76,
        )
        assert result.sound_type_label == "拖长喵叫"
        assert result.detected_species_label == "猫"

    def test_unknown_sound_type_label(self):
        result = ClassificationResult(
            detected_species="unknown",
            sound_type="unknown",
            emotion="unknown",
            intent="unknown",
            confidence=0.45,
        )
        assert result.sound_type_label == "unknown"
        assert result.detected_species_label == "未知"

    def test_confidence_text_rounds(self):
        result = ClassificationResult(
            detected_species="dog",
            sound_type="bark",
            emotion="alert",
            intent="alert",
            confidence=0.825,
        )
        assert result.confidence_text == "82%"
