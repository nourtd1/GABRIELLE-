from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class CropBase(BaseModel):
    crop_name: str
    planting_date: Optional[date] = None
    harvest_date: Optional[date] = None
    yield_kg: Optional[float] = None
    notes: Optional[str] = None


class CropCreate(CropBase):
    farm_id: int


class CropUpdate(CropBase):
    pass


class CropOut(CropBase):
    id: int
    farm_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
