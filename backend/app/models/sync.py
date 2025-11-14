from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class SyncQueueItem(Base):
    __tablename__ = "sync_queue"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    model = Column(String(100), nullable=False)
    op = Column(String(20), nullable=False)
    payload = Column(JSON, nullable=False)
    client_timestamp = Column(DateTime(timezone=True), nullable=False)
    server_timestamp = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    status = Column(String(20), nullable=False, default="pending")
    conflict_flag = Column(String(50), nullable=True)

    user = relationship("User")
