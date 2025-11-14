from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.farm import FarmCreate, FarmOut, FarmUpdate
from app.crud.farm import farm as farm_crud

router = APIRouter()


@router.get("/", response_model=List[FarmOut])
def list_farms(
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[FarmOut]:
    if current_user.role in ("admin", "manager"):
        return db.query(farm_crud.model).all()
    return farm_crud.get_multi_by_owner(db, current_user.id)


@router.post("/", response_model=FarmOut, status_code=201)
def create_farm(
    farm_in: FarmCreate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> FarmOut:
    if current_user.role not in ("admin", "manager") and farm_in.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Propriété invalide")
    return farm_crud.create(db, farm_in)


@router.put("/{farm_id}", response_model=FarmOut)
def update_farm(
    farm_id: int,
    farm_in: FarmUpdate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> FarmOut:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return farm_crud.update(db, db_obj=farm, obj_in=farm_in)


@router.delete("/{farm_id}", status_code=204)
def delete_farm(
    farm_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> None:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    farm_crud.remove(db, id=farm_id)
