from app.domain.entities import AudioRecord
from app.repositories.audio_repository import AudioRepository


class TestAudioRepository:
    def test_create_audio_record(self, db_session):
        repo = AudioRepository(db_session)
        record = AudioRecord(
            file_path="/storage/test.wav",
            original_filename="test.wav",
            file_ext="wav",
            file_size=1024,
        )
        result = repo.create(record)

        assert result.id is not None
        assert result.file_path == "/storage/test.wav"
        assert result.original_filename == "test.wav"
        assert result.file_size == 1024
        assert result.created_at is not None

    def test_create_with_pet_id(self, db_session):
        from app.domain.entities import Pet
        from app.repositories.pet_repository import PetRepository

        pet_repo = PetRepository(db_session)
        pet = Pet(name="Buddy", pet_type="dog")
        created_pet = pet_repo.create(pet)

        audio_repo = AudioRepository(db_session)
        record = AudioRecord(
            pet_id=created_pet.id,
            file_path="/storage/buddy.wav",
            file_ext="wav",
        )
        result = audio_repo.create(record)

        assert result.pet_id == created_pet.id

    def test_find_by_id(self, db_session):
        repo = AudioRepository(db_session)
        record = AudioRecord(file_path="/storage/find.wav", file_ext="wav")
        created = repo.create(record)

        found = repo.find_by_id(created.id)
        assert found is not None
        assert found.file_path == "/storage/find.wav"

    def test_find_by_id_not_found(self, db_session):
        repo = AudioRepository(db_session)
        assert repo.find_by_id(999) is None
