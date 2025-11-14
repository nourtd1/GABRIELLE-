from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.crop import CropCreate, CropOut, CropUpdate
from app.crud.crop import crop as crop_crud
from app.crud.farm import farm as farm_crud

router = APIRouter()


@router.get("/farm/{farm_id}", response_model=List[CropOut])
def list_crops(
    farm_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[CropOut]:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return crop_crud.get_by_farm(db, farm_id)


@router.post("/", response_model=CropOut, status_code=201)
def create_crop(
    crop_in: CropCreate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> CropOut:
    farm = farm_crud.get(db, crop_in.farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return crop_crud.create(db, crop_in)


@router.put("/{crop_id}", response_model=CropOut)
def update_crop(
    crop_id: int,
    crop_in: CropUpdate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> CropOut:
    crop = crop_crud.get(db, crop_id)
    if crop is None:
        raise HTTPException(status_code=404, detail="Culture introuvable")
    farm = farm_crud.get(db, crop.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return crop_crud.update(db, db_obj=crop, obj_in=crop_in)


@router.delete("/{crop_id}", status_code=204)
def delete_crop(
    crop_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> None:
    crop = crop_crud.get(db, crop_id)
    if crop is None:
        raise HTTPException(status_code=404, detail="Culture introuvable")
    farm = farm_crud.get(db, crop.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    crop_crud.remove(db, id=crop_id)
