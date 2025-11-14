from typing import List

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.farm import Farm
from app.schemas.farm import FarmCreate, FarmUpdate


class CRUDFarm(CRUDBase[Farm, FarmCreate, FarmUpdate]):
    def get_multi_by_owner(self, db: Session, owner_id: int) -> List[Farm]:
        return (
            db.query(self.model)
            .filter(self.model.owner_id == owner_id)
            .order_by(self.model.name)
            .all()
        )


farm = CRUDFarm(Farm)
