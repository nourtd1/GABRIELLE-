from datetime import datetime
from typing import List

from sqlalchemy.orm import Session

from app.models.sync import SyncQueueItem


def log_sync_item(
    db: Session,
    *,
    user_id: int,
    model: str,
    op: str,
    payload: dict,
    client_timestamp: datetime,
    status: str,
    conflict_flag: str | None = None,
) -> SyncQueueItem:
    item = SyncQueueItem(
        user_id=user_id,
        model=model,
        op=op,
        payload=payload,
        client_timestamp=client_timestamp,
        status=status,
        conflict_flag=conflict_flag,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def fetch_user_queue(db: Session, user_id: int) -> List[SyncQueueItem]:
    return (
        db.query(SyncQueueItem)
        .filter(SyncQueueItem.user_id == user_id)
        .order_by(SyncQueueItem.server_timestamp.desc())
        .limit(50)
        .all()
    )
