from typing import List

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.livestock import LivestockRecord
from app.schemas.livestock import LivestockCreate, LivestockUpdate


class CRUDLivestock(CRUDBase[LivestockRecord, LivestockCreate, LivestockUpdate]):
    def get_by_farm(self, db: Session, farm_id: int) -> List[LivestockRecord]:
        return db.query(self.model).filter(self.model.farm_id == farm_id).all()


livestock = CRUDLivestock(LivestockRecord)
