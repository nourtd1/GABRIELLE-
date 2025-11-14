from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.livestock import LivestockCreate, LivestockOut, LivestockUpdate
from app.crud.farm import farm as farm_crud
from app.crud.livestock import livestock as livestock_crud

router = APIRouter()


@router.get("/farm/{farm_id}", response_model=List[LivestockOut])
def list_livestock(
    farm_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[LivestockOut]:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return livestock_crud.get_by_farm(db, farm_id)


@router.post("/", response_model=LivestockOut, status_code=201)
def create_livestock(
    livestock_in: LivestockCreate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> LivestockOut:
    farm = farm_crud.get(db, livestock_in.farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return livestock_crud.create(db, livestock_in)


@router.put("/{livestock_id}", response_model=LivestockOut)
def update_livestock(
    livestock_id: int,
    livestock_in: LivestockUpdate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> LivestockOut:
    record = livestock_crud.get(db, livestock_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return livestock_crud.update(db, db_obj=record, obj_in=livestock_in)


@router.delete("/{livestock_id}", status_code=204)
def delete_livestock(
    livestock_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> None:
    record = livestock_crud.get(db, livestock_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    livestock_crud.remove(db, id=livestock_id)
