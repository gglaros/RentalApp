from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Index, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db.base import Base
from app.database.models.enums import ApplicationStatus

if TYPE_CHECKING:
    from app.database.models.property import Property
    from app.database.models.users import User

__all__ = ["ApplicationStatus", "TenantApplication"]


class TenantApplication(Base):
    __tablename__ = "tenant_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    status: Mapped[ApplicationStatus] = mapped_column(
        Enum(ApplicationStatus, native_enum=False), nullable=False, default=ApplicationStatus.PENDING
    )
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    property_id: Mapped[int] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True
    )

    tenant: Mapped["User"] = relationship(
        "User", back_populates="tenant_applications", foreign_keys="[TenantApplication.tenant_id]"
    )
    property: Mapped["Property"] = relationship(
        "Property", back_populates="tenant_applications", foreign_keys="[TenantApplication.property_id]"
    )

    __table_args__ = (
        UniqueConstraint("tenant_id", "property_id", name="uq_tenant_property_application"),
        Index("ix_tenant_apps_tenant_property", "tenant_id", "property_id"),
    )
