import pytest

from app.domain.entities import AnalysisResult, AudioRecord, Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.audio_repository import AudioRepository


class TestFeedbackRepository:
    def _create_analysis_result(self, db_session):
        audio_repo = AudioRepository(db_session)
        record = AudioRecord(file_path="/storage/test.wav", file_ext="wav")
        audio = audio_repo.create(record)

        analysis_repo = AnalysisRepository(db_session)
        result = AnalysisResult(audio_record_id=audio.id, detected_species="dog")
        return analysis_repo.create(result)

    def test_create_feedback(self, db_session):
        analysis = self._create_analysis_result(db_session)
        repo = FeedbackRepository(db_session)

        feedback = Feedback(
            analysis_result_id=analysis.id,
            feedback_type="accurate",
            comment="Looks correct",
        )
        created = repo.create(feedback)

        assert created.id is not None
        assert created.analysis_result_id == analysis.id
        assert created.feedback_type == "accurate"
        assert created.comment == "Looks correct"
        assert created.created_at is not None

    def test_find_by_analysis_id(self, db_session):
        analysis = self._create_analysis_result(db_session)
        repo = FeedbackRepository(db_session)

        feedback = Feedback(
            analysis_result_id=analysis.id,
            feedback_type="inaccurate",
        )
        repo.create(feedback)

        found = repo.find_by_analysis_id(analysis.id)
        assert found is not None
        assert found.feedback_type == "inaccurate"

    def test_find_by_analysis_id_not_found(self, db_session):
        repo = FeedbackRepository(db_session)
        assert repo.find_by_analysis_id(999) is None

    def test_update_feedback(self, db_session):
        analysis = self._create_analysis_result(db_session)
        repo = FeedbackRepository(db_session)

        feedback = Feedback(
            analysis_result_id=analysis.id,
            feedback_type="unsure",
            comment="Not sure",
        )
        created = repo.create(feedback)

        updated = repo.update(created.id, {
            "feedback_type": "accurate",
            "comment": "Actually correct",
        })
        assert updated.feedback_type == "accurate"
        assert updated.comment == "Actually correct"

    def test_update_feedback_not_found(self, db_session):
        repo = FeedbackRepository(db_session)
        with pytest.raises(ValueError, match="not found"):
            repo.update(999, {"feedback_type": "accurate"})
