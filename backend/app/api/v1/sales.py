from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.sale import SaleCreate, SaleOut, SaleUpdate
from app.crud.farm import farm as farm_crud
from app.crud.sale import sale as sale_crud

router = APIRouter()


@router.get("/farm/{farm_id}", response_model=List[SaleOut])
def list_sales(
    farm_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[SaleOut]:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return sale_crud.get_by_farm(db, farm_id)


@router.post("/", response_model=SaleOut, status_code=201)
def create_sale(
    sale_in: SaleCreate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> SaleOut:
    farm = farm_crud.get(db, sale_in.farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return sale_crud.create(db, sale_in)


@router.put("/{sale_id}", response_model=SaleOut)
def update_sale(
    sale_id: int,
    sale_in: SaleUpdate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> SaleOut:
    record = sale_crud.get(db, sale_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return sale_crud.update(db, db_obj=record, obj_in=sale_in)


@router.delete("/{sale_id}", status_code=204)
def delete_sale(
    sale_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> None:
    record = sale_crud.get(db, sale_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    sale_crud.remove(db, id=sale_id)
