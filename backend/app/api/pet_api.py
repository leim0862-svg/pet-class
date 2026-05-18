from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.entities import Pet
from app.domain.schemas import CreatePetRequest, PetResponse, UpdatePetRequest
from app.repositories.pet_repository import PetRepository

router = APIRouter(prefix="/api/v1/pets", tags=["pets"])


def _pet_to_response(pet: Pet) -> dict:
    personality_tags = None
    if pet.personality_tags:
        import json
        try:
            personality_tags = json.loads(pet.personality_tags)
        except (json.JSONDecodeError, TypeError):
            personality_tags = [pet.personality_tags]

    return {
        "id": pet.id,
        "name": pet.name,
        "pet_type": pet.pet_type,
        "breed": pet.breed,
        "age": pet.age,
        "gender": pet.gender,
        "personality_tags": personality_tags,
        "common_behaviors": pet.common_behaviors,
        "is_default": pet.is_default,
        "created_at": pet.created_at,
        "updated_at": pet.updated_at,
    }


@router.get("", response_model=list[PetResponse])
def list_pets(db: Session = Depends(get_db)):
    repo = PetRepository(db)
    pets = repo.find_all()
    return [_pet_to_response(p) for p in pets]


@router.post("", response_model=PetResponse, status_code=201)
def create_pet(request: CreatePetRequest, db: Session = Depends(get_db)):
    import json

    repo = PetRepository(db)
    pet = Pet(
        name=request.name,
        pet_type=request.pet_type,
        breed=request.breed,
        age=request.age,
        gender=request.gender,
        personality_tags=json.dumps(request.personality_tags, ensure_ascii=False) if request.personality_tags else None,
        common_behaviors=request.common_behaviors,
        is_default=request.is_default or False,
    )
    pet = repo.create(pet)
    return _pet_to_response(pet)


@router.get("/{pet_id}", response_model=PetResponse)
def get_pet(pet_id: int, db: Session = Depends(get_db)):
    repo = PetRepository(db)
    pet = repo.find_by_id(pet_id)
    if pet is None:
        raise HTTPException(status_code=404, detail=f"宠物不存在(id={pet_id})")
    return _pet_to_response(pet)


@router.put("/{pet_id}", response_model=PetResponse)
def update_pet(pet_id: int, request: UpdatePetRequest, db: Session = Depends(get_db)):
    import json

    repo = PetRepository(db)
    update_data = {}
    for field_name, value in request.model_dump(exclude_unset=True).items():
        if field_name == "personality_tags" and value is not None:
            update_data[field_name] = json.dumps(value, ensure_ascii=False)
        else:
            update_data[field_name] = value

    try:
        pet = repo.update(pet_id, update_data)
    except ValueError:
        raise HTTPException(status_code=404, detail=f"宠物不存在(id={pet_id})")
    return _pet_to_response(pet)


@router.delete("/{pet_id}", status_code=204)
def delete_pet(pet_id: int, db: Session = Depends(get_db)):
    repo = PetRepository(db)
    try:
        repo.delete(pet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail=f"宠物不存在(id={pet_id})")
