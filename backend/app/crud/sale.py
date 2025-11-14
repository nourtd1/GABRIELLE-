from typing import List

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.sale import SaleRecord
from app.schemas.sale import SaleCreate, SaleUpdate


class CRUDSale(CRUDBase[SaleRecord, SaleCreate, SaleUpdate]):
    def get_by_farm(self, db: Session, farm_id: int) -> List[SaleRecord]:
        return db.query(self.model).filter(self.model.farm_id == farm_id).all()


sale = CRUDSale(SaleRecord)
