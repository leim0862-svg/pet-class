from app.domain.entities import AnalysisResult, AudioRecord
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.audio_repository import AudioRepository


class TestAnalysisRepository:
    def _create_audio_record(self, db_session):
        audio_repo = AudioRepository(db_session)
        record = AudioRecord(file_path="/storage/test.wav", file_ext="wav")
        return audio_repo.create(record)

    def test_create_analysis_result(self, db_session):
        audio = self._create_audio_record(db_session)
        repo = AnalysisRepository(db_session)

        result = AnalysisResult(
            audio_record_id=audio.id,
            detected_species="dog",
            sound_type="short_bark",
            emotion="excited",
            intent="attention_seeking",
            confidence=0.85,
            summary="Test summary",
        )
        created = repo.create(result)

        assert created.id is not None
        assert created.detected_species == "dog"
        assert created.confidence == 0.85
        assert created.created_at is not None

    def test_find_by_id(self, db_session):
        audio = self._create_audio_record(db_session)
        repo = AnalysisRepository(db_session)

        result = AnalysisResult(
            audio_record_id=audio.id,
            detected_species="cat",
        )
        created = repo.create(result)

        found = repo.find_by_id(created.id)
        assert found is not None
        assert found.detected_species == "cat"

    def test_find_by_id_not_found(self, db_session):
        repo = AnalysisRepository(db_session)
        assert repo.find_by_id(999) is None

    def test_list_history_no_filter(self, db_session):
        audio = self._create_audio_record(db_session)
        repo = AnalysisRepository(db_session)

        for i in range(5):
            result = AnalysisResult(
                audio_record_id=audio.id,
                detected_species="dog",
                summary=f"Result {i}",
            )
            repo.create(result)

        page = repo.list_history(limit=3, offset=0)
        assert page["total"] == 5
        assert page["limit"] == 3
        assert page["offset"] == 0
        assert len(page["items"]) == 3

    def test_list_history_with_pet_id_filter(self, db_session):
        from app.domain.entities import Pet
        from app.repositories.pet_repository import PetRepository

        pet_repo = PetRepository(db_session)
        pet = Pet(name="Buddy", pet_type="dog")
        created_pet = pet_repo.create(pet)

        audio = self._create_audio_record(db_session)
        repo = AnalysisRepository(db_session)

        # Create results: 2 with pet_id, 1 without
        repo.create(
            AnalysisResult(
                audio_record_id=audio.id,
                pet_id=created_pet.id,
                detected_species="dog",
            )
        )
        repo.create(
            AnalysisResult(
                audio_record_id=audio.id,
                pet_id=created_pet.id,
                detected_species="dog",
            )
        )
        repo.create(
            AnalysisResult(
                audio_record_id=audio.id,
                detected_species="cat",
            )
        )

        page = repo.list_history(pet_id=created_pet.id)
        assert page["total"] == 2
        assert len(page["items"]) == 2
        assert all(item.pet_id == created_pet.id for item in page["items"])

    def test_list_history_ordered_by_created_at_desc(self, db_session):
        audio = self._create_audio_record(db_session)
        repo = AnalysisRepository(db_session)

        repo.create(
            AnalysisResult(
                audio_record_id=audio.id, summary="first"
            )
        )
        repo.create(
            AnalysisResult(
                audio_record_id=audio.id, summary="second"
            )
        )

        page = repo.list_history()
        assert page["items"][0].summary == "second"
        assert page["items"][1].summary == "first"
