from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class SaleBase(BaseModel):
    item: str
    quantity: Optional[float] = None
    amount: float
    customer: Optional[str] = None
    sale_date: date


class SaleCreate(SaleBase):
    farm_id: int


class SaleUpdate(SaleBase):
    pass


class SaleOut(SaleBase):
    id: int
    farm_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
