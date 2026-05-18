import pytest

from app.domain.entities import Pet
from app.repositories.pet_repository import PetRepository


class TestPetRepository:
    def test_create_pet(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="Buddy", pet_type="dog", breed="Golden Retriever")
        result = repo.create(pet)

        assert result.id is not None
        assert result.name == "Buddy"
        assert result.pet_type == "dog"
        assert result.breed == "Golden Retriever"
        assert result.created_at is not None

    def test_find_by_id(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="Kitty", pet_type="cat")
        created = repo.create(pet)

        found = repo.find_by_id(created.id)
        assert found is not None
        assert found.name == "Kitty"

    def test_find_by_id_not_found(self, db_session):
        repo = PetRepository(db_session)
        assert repo.find_by_id(999) is None

    def test_find_all_ordered_by_created_at_desc(self, db_session):
        repo = PetRepository(db_session)

        pet1 = Pet(name="First", pet_type="dog")
        repo.create(pet1)

        pet2 = Pet(name="Second", pet_type="cat")
        repo.create(pet2)

        pets = repo.find_all()
        assert len(pets) == 2
        assert pets[0].name == "Second"
        assert pets[1].name == "First"

    def test_find_default_none(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="NoDefault", pet_type="dog", is_default=False)
        repo.create(pet)

        assert repo.find_default() is None

    def test_find_default(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="Default", pet_type="dog", is_default=True)
        repo.create(pet)

        found = repo.find_default()
        assert found is not None
        assert found.name == "Default"
        assert found.is_default is True

    def test_update_pet(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="OldName", pet_type="dog")
        created = repo.create(pet)

        updated = repo.update(created.id, {"name": "NewName", "breed": "Poodle"})
        assert updated.name == "NewName"
        assert updated.breed == "Poodle"

    def test_update_pet_not_found(self, db_session):
        repo = PetRepository(db_session)
        with pytest.raises(ValueError, match="not found"):
            repo.update(999, {"name": "X"})

    def test_update_ignores_none_values(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="Original", pet_type="dog", breed="Labrador")
        created = repo.create(pet)

        updated = repo.update(created.id, {"name": None, "breed": "Poodle"})
        assert updated.name == "Original"
        assert updated.breed == "Poodle"

    def test_delete_pet(self, db_session):
        repo = PetRepository(db_session)
        pet = Pet(name="ToDelete", pet_type="dog")
        created = repo.create(pet)

        repo.delete(created.id)
        assert repo.find_by_id(created.id) is None

    def test_delete_pet_not_found(self, db_session):
        repo = PetRepository(db_session)
        with pytest.raises(ValueError, match="not found"):
            repo.delete(999)

    def test_set_default(self, db_session):
        repo = PetRepository(db_session)

        # Create two pets, first one is default
        pet1 = Pet(name="First", pet_type="dog", is_default=True)
        repo.create(pet1)
        pet2 = Pet(name="Second", pet_type="cat", is_default=False)
        created2 = repo.create(pet2)

        # Set second as default
        result = repo.set_default(created2.id)
        assert result.is_default is True

        # Verify first is no longer default
        found1 = repo.find_by_id(1)
        assert found1.is_default is False

    def test_set_default_pet_not_found(self, db_session):
        repo = PetRepository(db_session)
        with pytest.raises(ValueError, match="not found"):
            repo.set_default(999)
