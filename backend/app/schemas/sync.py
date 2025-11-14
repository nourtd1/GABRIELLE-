from datetime import datetime
from typing import Any, List

from pydantic import BaseModel


class SyncItem(BaseModel):
    id_local: str
    model: str
    payload: dict[str, Any]
    op: str
    timestamp: datetime


class SyncBatchRequest(BaseModel):
    items: List[SyncItem]


class SyncResult(BaseModel):
    id_local: str
    status: str
    server_timestamp: datetime
    conflict: bool = False
    conflict_reason: str | None = None
