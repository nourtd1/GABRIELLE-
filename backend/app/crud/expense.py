from typing import List

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.expense import ExpenseRecord
from app.schemas.expense import ExpenseCreate, ExpenseUpdate


class CRUDExpense(CRUDBase[ExpenseRecord, ExpenseCreate, ExpenseUpdate]):
    def get_by_farm(self, db: Session, farm_id: int) -> List[ExpenseRecord]:
        return db.query(self.model).filter(self.model.farm_id == farm_id).all()


expense = CRUDExpense(ExpenseRecord)
