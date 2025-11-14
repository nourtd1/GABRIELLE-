from datetime import date, datetime

from pydantic import BaseModel


class ExpenseBase(BaseModel):
    category: str
    description: str | None = None
    amount: float
    expense_date: date


class ExpenseCreate(ExpenseBase):
    farm_id: int


class ExpenseUpdate(ExpenseBase):
    pass


class ExpenseOut(ExpenseBase):
    id: int
    farm_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
