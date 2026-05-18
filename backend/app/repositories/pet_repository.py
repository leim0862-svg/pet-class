from typing import List, Optional

from sqlalchemy.orm import Session

from app.domain.entities import Pet


class PetRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, pet: Pet) -> Pet:
        self.db.add(pet)
        self.db.commit()
        self.db.refresh(pet)
        return pet

    def find_by_id(self, pet_id: int) -> Optional[Pet]:
        return self.db.query(Pet).filter(Pet.id == pet_id).first()

    def find_all(self) -> List[Pet]:
        return (
            self.db.query(Pet)
            .order_by(Pet.created_at.desc(), Pet.id.desc())
            .all()
        )

    def find_default(self) -> Optional[Pet]:
        return self.db.query(Pet).filter(Pet.is_default == True).first()

    def update(self, pet_id: int, data: dict) -> Pet:
        pet = self.find_by_id(pet_id)
        if pet is None:
            raise ValueError(f"Pet with id {pet_id} not found")
        for key, value in data.items():
            if value is not None:
                setattr(pet, key, value)
        self.db.commit()
        self.db.refresh(pet)
        return pet

    def delete(self, pet_id: int) -> None:
        pet = self.find_by_id(pet_id)
        if pet is None:
            raise ValueError(f"Pet with id {pet_id} not found")
        self.db.delete(pet)
        self.db.commit()

    def set_default(self, pet_id: int) -> Pet:
        # Clear all defaults first
        self.db.query(Pet).filter(Pet.is_default == True).update(
            {"is_default": False}
        )
        self.db.flush()

        # Set the target pet as default
        pet = self.find_by_id(pet_id)
        if pet is None:
            raise ValueError(f"Pet with id {pet_id} not found")
        pet.is_default = True
        self.db.commit()
        self.db.refresh(pet)
        return pet
