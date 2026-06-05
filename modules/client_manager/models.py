"""Client ORM model — a customer of a CA firm."""

from enum import Enum

from sqlalchemy import JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from core.base_models import (
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from core.database import Base


class ClientType(str, Enum):
    INDIVIDUAL = "individual"
    PROPRIETORSHIP = "proprietorship"
    PARTNERSHIP = "partnership"
    LLP = "llp"
    PRIVATE_LIMITED = "private_limited"
    PUBLIC_LIMITED = "public_limited"
    HUF = "huf"
    TRUST = "trust"
    SOCIETY = "society"


class Client(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    __tablename__ = "clients"
    __table_args__ = (
        UniqueConstraint("tenant_id", "pan", name="uq_clients_tenant_pan"),
        UniqueConstraint("tenant_id", "phone", name="uq_clients_tenant_phone"),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    pan: Mapped[str | None] = mapped_column(String(10), nullable=True, index=True)
    gstin: Mapped[str | None] = mapped_column(String(15), nullable=True, index=True)

    client_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ClientType.INDIVIDUAL.value,
    )

    # Services this client uses — JSON array of strings: ["gst", "itr", "tds", "roc"]
    services: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pincode: Mapped[str | None] = mapped_column(String(10), nullable=True)

    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)

    def __repr__(self) -> str:
        return f"<Client id={self.id} name={self.name!r} tenant={self.tenant_id}>"
