from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FarmBase(BaseModel):
    name: str
    location: Optional[str] = None
    area_size_ha: Optional[float] = Field(default=None, ge=0)


class FarmCreate(FarmBase):
    owner_id: int


class FarmUpdate(FarmBase):
    pass


class FarmOut(FarmBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
