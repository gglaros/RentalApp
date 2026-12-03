from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db.base import Base
from app.database.models.enums import PropertyStatus

if TYPE_CHECKING:
    from app.database.models.ownerApplication import OwnerApplication
    from app.database.models.propertyImage import PropertyImage
    from app.database.models.tenantApplication import TenantApplication
    from app.database.models.users import User


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Property(Base):
    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    address: Mapped[str] = mapped_column(String(200), nullable=True)
    unit_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(String(200), nullable=False)
    square_feet: Mapped[int] = mapped_column(Integer, nullable=False)
    image: Mapped[str | None] = mapped_column(String(500), nullable=True)
    year_built: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=PropertyStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now, nullable=False
    )
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    owner: Mapped["User"] = relationship("User", back_populates="properties")
    owner_applications: Mapped[list["OwnerApplication"]] = relationship(
        "OwnerApplication",
        back_populates="property",
        foreign_keys="[OwnerApplication.property_id]",
        cascade="all, delete-orphan",
    )
    tenant_applications: Mapped[list["TenantApplication"]] = relationship(
        "TenantApplication",
        back_populates="property",
        foreign_keys="[TenantApplication.property_id]",
        cascade="all, delete-orphan",
    )
    images: Mapped[list["PropertyImage"]] = relationship(
        "PropertyImage",
        back_populates="property",
        cascade="all, delete-orphan",
        order_by="PropertyImage.position",
    )

    __table_args__ = (
        UniqueConstraint("id", "owner_id", name="uq_property_id_owner"),
        UniqueConstraint("address", "unit_number", name="uq_address_unit"),
        Index("ix_properties_owner_id", "owner_id"),
        Index("ix_properties_status", "status"),
    )
