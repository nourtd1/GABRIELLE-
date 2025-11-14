from typing import List

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.crop import CropRecord
from app.schemas.crop import CropCreate, CropUpdate


class CRUDCrop(CRUDBase[CropRecord, CropCreate, CropUpdate]):
    def get_by_farm(self, db: Session, farm_id: int) -> List[CropRecord]:
        return db.query(self.model).filter(self.model.farm_id == farm_id).all()


crop = CRUDCrop(CropRecord)
