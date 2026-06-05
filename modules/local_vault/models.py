"""LocalDocument ORM model — metadata for a file stored on the CA's local disk.

The actual bytes live on the filesystem under settings.local_vault_root.
This row records the on-disk path plus searchable metadata.
"""

from enum import Enum

from sqlalchemy import BigInteger, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from core.base_models import (
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from core.database import Base


class DocumentCategory(str, Enum):
    """Top-level filing buckets — mirrors the folder names on disk."""

    GST = "gst"
    TDS = "tds"
    ITR = "itr"
    AUDIT = "audit"
    ROC = "roc"
    BANK = "bank"
    INVOICES = "invoices"
    PAYROLL = "payroll"
    KYC = "kyc"
    CORRESPONDENCE = "correspondence"
    MISC = "misc"


class LocalDocument(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    __tablename__ = "local_documents"
    __table_args__ = (
        # Most common access pattern: list a client's docs by category, recent first.
        Index("ix_local_documents_tenant_client_cat", "tenant_id", "client_id", "category"),
    )

    client_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("clients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Original filename as uploaded by the user — preserved for downloads.
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)

    # Filename actually used on disk (timestamp-prefixed, sanitised).
    stored_filename: Mapped[str] = mapped_column(String(500), nullable=False)

    # Path RELATIVE to settings.local_vault_root, using forward slashes.
    # Example: "demo/Sharma_Textiles__a1b2c3d4/2025-26/gst/2025-09-17_GSTR-3B.pdf"
    # Storing relative keeps rows portable if the root is moved between machines.
    relative_path: Mapped[str] = mapped_column(String(1000), nullable=False, unique=True)

    category: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=DocumentCategory.MISC.value,
        index=True,
    )

    # Financial year label, e.g. "2025-26". Free-form so non-Indian fiscal periods work too.
    fiscal_year: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)

    # Period within the FY (e.g. "Aug 2025", "Q2", "FY"). Optional.
    period: Mapped[str | None] = mapped_column(String(50), nullable=True)

    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    content_type: Mapped[str | None] = mapped_column(String(120), nullable=True)

    # SHA-256 hex digest of file contents — used to detect duplicate uploads.
    sha256: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)

    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)

    # Who uploaded — free-form for now (auth module will fill this with user id later).
    uploaded_by: Mapped[str | None] = mapped_column(String(120), nullable=True)

    def __repr__(self) -> str:
        return (
            f"<LocalDocument id={self.id} name={self.original_filename!r} "
            f"client={self.client_id} cat={self.category}>"
        )
