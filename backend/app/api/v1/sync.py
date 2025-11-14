from datetime import datetime
from typing import Dict, List, Tuple

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crud import crop, expense, farm, livestock, sale, sync as sync_crud
from app.deps import get_authenticated_user, get_db_session
from app.models.user import User
from app.schemas.sync import SyncBatchRequest, SyncResult

router = APIRouter()


MODEL_CRUD_MAP = {
    "farm": farm.farm,
    "crop": crop.crop,
    "livestock": livestock.livestock,
    "sale": sale.sale,
    "expense": expense.expense,
}


def filter_payload(model, payload: Dict) -> Dict:
    allowed = {column.name for column in model.__table__.columns}  # type: ignore[attr-defined]
    return {key: value for key, value in payload.items() if key in allowed}


def last_write_wins(
    db: Session,
    *,
    model_key: str,
    op: str,
    payload: Dict,
    client_timestamp: datetime,
) -> Tuple[bool, str | None]:
    crud = MODEL_CRUD_MAP.get(model_key)
    if crud is None:
        return True, "Modèle inconnu"

    cleaned_payload = filter_payload(crud.model, payload)

    if op == "create":
        crud.create(db, cleaned_payload)
        return False, None

    target_id = cleaned_payload.get("id")
    if not target_id:
        return True, "Identifiant manquant"

    instance = crud.get(db, target_id)
    if instance is None:
        if op == "update":
            crud.create(db, cleaned_payload)
            return False, None
        return True, "Objet introuvable"

    server_ts = getattr(instance, "updated_at", None)
    if server_ts and server_ts > client_timestamp:
        return True, "Version plus récente sur le serveur"

    if op == "update":
        crud.update(db, db_obj=instance, obj_in=cleaned_payload)
    elif op == "delete":
        crud.remove(db, id=target_id)
    else:
        return True, "Opération inconnue"
    return False, None


@router.post("/", response_model=List[SyncResult])
def sync_batch(
    batch: SyncBatchRequest,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(get_authenticated_user),
) -> List[SyncResult]:
    results: List[SyncResult] = []
    for item in batch.items:
        conflict, reason = last_write_wins(
            db,
            model_key=item.model,
            op=item.op,
            payload=item.payload,
            client_timestamp=item.timestamp,
        )
        record = sync_crud.log_sync_item(
            db,
            user_id=current_user.id,
            model=item.model,
            op=item.op,
            payload=item.payload,
            client_timestamp=item.timestamp,
            status="conflict" if conflict else "synced",
            conflict_flag=reason,
        )
        results.append(
            SyncResult(
                id_local=item.id_local,
                status="conflict" if conflict else "synced",
                server_timestamp=record.server_timestamp,
                conflict=conflict,
                conflict_reason=reason,
            )
        )
    return results
