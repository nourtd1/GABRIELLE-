from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Farm(Base):
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    area_size_ha = Column(Float, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner = relationship("User", back_populates="farms")
    crops = relationship("CropRecord", back_populates="farm", cascade="all, delete-orphan")
    livestock = relationship(
        "LivestockRecord", back_populates="farm", cascade="all, delete-orphan"
    )
    sales = relationship("SaleRecord", back_populates="farm", cascade="all, delete-orphan")
    expenses = relationship(
        "ExpenseRecord", back_populates="farm", cascade="all, delete-orphan"
    )
