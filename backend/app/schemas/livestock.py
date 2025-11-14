from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class LivestockBase(BaseModel):
    animal_type: str
    health_status: Optional[str] = None
    vaccination_date: Optional[date] = None
    production: Optional[float] = None
    notes: Optional[str] = None


class LivestockCreate(LivestockBase):
    farm_id: int


class LivestockUpdate(LivestockBase):
    pass


class LivestockOut(LivestockBase):
    id: int
    farm_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
