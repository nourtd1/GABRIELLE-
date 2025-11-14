from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.expense import ExpenseCreate, ExpenseOut, ExpenseUpdate
from app.crud.expense import expense as expense_crud
from app.crud.farm import farm as farm_crud

router = APIRouter()


@router.get("/farm/{farm_id}", response_model=List[ExpenseOut])
def list_expenses(
    farm_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[ExpenseOut]:
    farm = farm_crud.get(db, farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return expense_crud.get_by_farm(db, farm_id)


@router.post("/", response_model=ExpenseOut, status_code=201)
def create_expense(
    expense_in: ExpenseCreate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> ExpenseOut:
    farm = farm_crud.get(db, expense_in.farm_id)
    if farm is None:
        raise HTTPException(status_code=404, detail="Ferme introuvable")
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return expense_crud.create(db, expense_in)


@router.put("/{expense_id}", response_model=ExpenseOut)
def update_expense(
    expense_id: int,
    expense_in: ExpenseUpdate,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> ExpenseOut:
    record = expense_crud.get(db, expense_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Dépense introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return expense_crud.update(db, db_obj=record, obj_in=expense_in)


@router.delete("/{expense_id}", status_code=204)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> None:
    record = expense_crud.get(db, expense_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Dépense introuvable")
    farm = farm_crud.get(db, record.farm_id)
    if current_user.role not in ("admin", "manager") and farm.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    expense_crud.remove(db, id=expense_id)
