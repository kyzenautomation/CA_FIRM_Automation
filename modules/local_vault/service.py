"""
LocalVault service — owns both the DB row and the file on disk.

Disk layout (rooted at settings.local_vault_root):

    <root>/
      <tenant-subdomain>/
        <Client_Name>__<id8>/
          <FY>/                       e.g. 2025-26
            <category>/                e.g. gst, tds, bank
              [<period>/]              e.g. January, Q1 — only for GST + TDS
              <YYYY-MM-DD>_<safe-original-filename>

If FY is not supplied, files land under <Client>/_unfiled/<category>/.

GST and TDS use the period as an extra sub-folder so a CA can navigate to
"all of January's GST docs" or "Q1 TDS" directly in the file tree. Other
categories store period only as metadata, not as a folder.

KYC is special: KYC docs (PAN, Aadhaar, address proof, etc.) don't change year
to year, so they sit directly under <Client>/KYC/ with no FY segment.

Soft-delete moves the file into a sibling `_trash/` directory under the tenant
root rather than removing it — easy to recover if a CA deletes by mistake.
"""

from __future__ import annotations

import hashlib
import re
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from core.config import settings
from core.exceptions import ConflictError, NotFoundError, ValidationError
from core.logging import get_logger
from modules.client_manager.repository import ClientRepository
from modules.local_vault.models import DocumentCategory, LocalDocument
from modules.local_vault.repository import LocalDocumentRepository
from modules.local_vault.schemas import DocumentUpdate
from modules.tenants.repository import TenantRepository

logger = get_logger(__name__)


# ── filename / path sanitisation ────────────────────────────────────────────

# Windows + POSIX safe set: letters, digits, dot, dash, underscore. Spaces -> _.
_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")


def _slugify(value: str, *, max_len: int = 80) -> str:
    """Make a string safe for use as a filename or folder name on Windows + POSIX."""
    value = (value or "").strip()
    value = value.replace(" ", "_")
    value = _SAFE_CHARS.sub("_", value)
    value = re.sub(r"_+", "_", value).strip("._-")
    if not value:
        value = "untitled"
    return value[:max_len]


def _client_folder_name(client_name: str, client_id: str) -> str:
    """Folder name combining a slug of the client name + first 8 chars of the UUID."""
    slug = _slugify(client_name, max_len=60)
    return f"{slug}__{client_id[:8]}"


# Categories that nest by period on disk (month for GST, quarter for TDS).
# Other categories store the period only as metadata.
_PERIOD_NESTED_CATEGORIES = {DocumentCategory.GST.value, DocumentCategory.TDS.value}


def _category_target_dir(
    client_dir: Path,
    category: str,
    fiscal_year: str | None,
    period: str | None,
) -> Path:
    """Resolve the on-disk folder for a document based on its category metadata."""
    if category == DocumentCategory.KYC.value:
        # KYC sits directly under the client — year-agnostic, no category sub-folder.
        return client_dir / "KYC"
    fy_segment = _slugify(fiscal_year, max_len=20) if fiscal_year else "_unfiled"
    cat_segment = _slugify(category, max_len=30)
    base = client_dir / fy_segment / cat_segment
    if category in _PERIOD_NESTED_CATEGORIES and period:
        base = base / _slugify(period, max_len=30)
    return base


# ── service ─────────────────────────────────────────────────────────────────


class LocalVaultService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LocalDocumentRepository(db)
        self.tenant_repo = TenantRepository(db)
        self.client_repo = ClientRepository(db)

    # — paths —

    @property
    def vault_root(self) -> Path:
        return Path(settings.local_vault_root).resolve()

    def ensure_root(self) -> Path:
        root = self.vault_root
        root.mkdir(parents=True, exist_ok=True)
        return root

    def _tenant_folder(self, tenant_id: str) -> tuple[Path, str]:
        tenant = self.tenant_repo.get_by_id(tenant_id)
        if not tenant:
            raise NotFoundError(f"Tenant '{tenant_id}' not found")
        sub = _slugify(tenant.subdomain or tenant.name, max_len=60)
        return self.vault_root / sub, sub

    def _client_folder(self, tenant_id: str, client_id: str) -> tuple[Path, str]:
        client = self.client_repo.get_by_id(tenant_id, client_id)
        if not client:
            raise NotFoundError(f"Client '{client_id}' not found")
        tenant_dir, _ = self._tenant_folder(tenant_id)
        cf = _client_folder_name(client.name, client.id)
        return tenant_dir / cf, cf

    def absolute_path(self, doc: LocalDocument) -> Path:
        return (self.vault_root / doc.relative_path).resolve()

    # — upload —

    def upload(
        self,
        tenant_id: str,
        client_id: str,
        *,
        file_bytes: bytes,
        original_filename: str,
        content_type: str | None = None,
        category: DocumentCategory = DocumentCategory.MISC,
        fiscal_year: str | None = None,
        period: str | None = None,
        notes: str | None = None,
        uploaded_by: str | None = None,
    ) -> LocalDocument:
        """Persist file to disk + DB. Idempotent on (client + sha256)."""

        if not file_bytes:
            raise ValidationError("Empty file rejected")

        max_bytes = settings.local_vault_max_upload_bytes
        if len(file_bytes) > max_bytes:
            raise ValidationError(
                f"File too large: {len(file_bytes)} bytes (limit {max_bytes})"
            )

        tenant_dir, tenant_slug = self._tenant_folder(tenant_id)
        client_dir, client_folder = self._client_folder(tenant_id, client_id)

        # Compute hash for dedupe
        sha = hashlib.sha256(file_bytes).hexdigest()
        existing = self.repo.get_by_sha256(tenant_id, client_id, sha)
        if existing:
            # Same client uploaded the same bytes twice — return the existing row
            # rather than creating a duplicate file.
            logger.info(
                "vault_upload_dedupe",
                tenant_id=tenant_id,
                client_id=client_id,
                doc_id=existing.id,
            )
            return existing

        cat_value = category.value if isinstance(category, DocumentCategory) else str(category)
        if cat_value == DocumentCategory.KYC.value:
            # KYC sits directly under the client folder — same docs apply every year.
            fiscal_year = None
        target_dir = _category_target_dir(client_dir, cat_value, fiscal_year, period)
        target_dir.mkdir(parents=True, exist_ok=True)

        date_prefix = date.today().isoformat()
        safe_original = _slugify(original_filename, max_len=120) or "file"
        # Avoid clobbering existing files: append a counter if needed.
        candidate = f"{date_prefix}_{safe_original}"
        target = target_dir / candidate
        n = 1
        while target.exists():
            stem = Path(candidate).stem
            ext = Path(candidate).suffix
            target = target_dir / f"{stem}_{n}{ext}"
            n += 1

        # Write the bytes. Atomic-ish: write to .part, rename when done.
        tmp = target.with_suffix(target.suffix + ".part")
        tmp.write_bytes(file_bytes)
        tmp.replace(target)

        rel_path = target.resolve().relative_to(self.vault_root).as_posix()

        doc = LocalDocument(
            tenant_id=tenant_id,
            client_id=client_id,
            original_filename=original_filename,
            stored_filename=target.name,
            relative_path=rel_path,
            category=cat_value,
            fiscal_year=fiscal_year,
            period=period,
            size_bytes=len(file_bytes),
            content_type=content_type,
            sha256=sha,
            notes=notes,
            uploaded_by=uploaded_by,
        )
        try:
            doc = self.repo.add(doc)
            self.db.commit()
        except Exception:
            # Roll back: don't leave an orphan file on disk if the DB write fails.
            self.db.rollback()
            try:
                target.unlink(missing_ok=True)
            except OSError:
                pass
            raise

        logger.info(
            "vault_upload",
            tenant_id=tenant_id,
            client_id=client_id,
            doc_id=doc.id,
            path=rel_path,
            bytes=len(file_bytes),
        )
        return doc

    # — read —

    def get(self, tenant_id: str, doc_id: str) -> LocalDocument:
        doc = self.repo.get_by_id(tenant_id, doc_id)
        if not doc:
            raise NotFoundError(f"Document '{doc_id}' not found")
        return doc

    def list_documents(
        self,
        tenant_id: str,
        *,
        client_id: str | None = None,
        category: str | None = None,
        fiscal_year: str | None = None,
        search: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[LocalDocument], int]:
        return self.repo.list_for_tenant(
            tenant_id,
            client_id=client_id,
            category=category,
            fiscal_year=fiscal_year,
            search=search,
            limit=limit,
            offset=offset,
        )

    def stats(self, tenant_id: str) -> tuple[int, int, dict[str, int]]:
        return self.repo.stats(tenant_id)

    def read_bytes(self, tenant_id: str, doc_id: str) -> tuple[LocalDocument, bytes]:
        doc = self.get(tenant_id, doc_id)
        path = self.absolute_path(doc)
        if not path.is_file():
            raise NotFoundError(
                f"File missing on disk for document '{doc_id}' (path: {doc.relative_path})"
            )
        return doc, path.read_bytes()

    # — update / delete —

    def update_metadata(
        self, tenant_id: str, doc_id: str, payload: DocumentUpdate
    ) -> LocalDocument:
        doc = self.get(tenant_id, doc_id)
        updates = payload.model_dump(exclude_unset=True)

        # If category, fiscal_year, or period change — move the file so on-disk
        # layout stays in sync (period nests for GST/TDS, so it affects the path).
        cat = updates.get("category")
        fy = updates.get("fiscal_year", doc.fiscal_year)
        period = updates.get("period", doc.period)
        if (cat is not None) or ("fiscal_year" in updates) or ("period" in updates):
            new_cat = (cat.value if hasattr(cat, "value") else cat) or doc.category
            # KYC ignores fiscal year — clear it so disk + DB stay consistent.
            if new_cat == DocumentCategory.KYC.value:
                fy = None
            self._relocate(doc, new_category=new_cat, new_fy=fy, new_period=period)
            doc.category = new_cat
            doc.fiscal_year = fy
            doc.period = period

        if "notes" in updates:
            doc.notes = updates["notes"]

        self.repo.update(doc)
        self.db.commit()
        return doc

    def _relocate(
        self,
        doc: LocalDocument,
        *,
        new_category: str,
        new_fy: str | None,
        new_period: str | None,
    ) -> None:
        """Move the file on disk to reflect updated category / FY / period metadata."""
        old_abs = self.absolute_path(doc)
        if not old_abs.is_file():
            # File missing — nothing to move; metadata update still valid.
            return

        client_dir, _ = self._client_folder(doc.tenant_id, doc.client_id)
        new_dir = _category_target_dir(client_dir, new_category, new_fy, new_period)
        new_dir.mkdir(parents=True, exist_ok=True)

        target = new_dir / doc.stored_filename
        n = 1
        while target.exists() and target != old_abs:
            stem = Path(doc.stored_filename).stem
            ext = Path(doc.stored_filename).suffix
            target = new_dir / f"{stem}_{n}{ext}"
            n += 1

        if target == old_abs:
            return

        shutil.move(str(old_abs), str(target))
        doc.relative_path = target.resolve().relative_to(self.vault_root).as_posix()
        doc.stored_filename = target.name

    def delete(self, tenant_id: str, doc_id: str) -> None:
        """Soft-delete row + move file into <tenant>/_trash/<timestamp>_<name>."""
        doc = self.get(tenant_id, doc_id)
        old_abs = self.absolute_path(doc)

        if old_abs.is_file():
            tenant_dir, _ = self._tenant_folder(tenant_id)
            trash_dir = tenant_dir / "_trash"
            trash_dir.mkdir(parents=True, exist_ok=True)
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            trash_target = trash_dir / f"{ts}_{doc.stored_filename}"
            n = 1
            while trash_target.exists():
                trash_target = trash_dir / f"{ts}_{n}_{doc.stored_filename}"
                n += 1
            try:
                shutil.move(str(old_abs), str(trash_target))
            except OSError as e:
                logger.warning(
                    "vault_trash_move_failed",
                    doc_id=doc_id,
                    path=str(old_abs),
                    error=str(e),
                )

        self.repo.delete(doc)
        self.db.commit()
        logger.info("vault_deleted", tenant_id=tenant_id, doc_id=doc_id)
