"""Business logic for client management."""

import csv
import io
from typing import IO

from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.orm import Session

from core.exceptions import ConflictError, NotFoundError
from core.logging import get_logger
from modules.client_manager.models import Client
from modules.client_manager.repository import ClientRepository
from modules.client_manager.schemas import (
    ClientCreate,
    ClientImportResult,
    ClientUpdate,
    ImportRowError,
)
from modules.tenants.repository import TenantRepository

logger = get_logger(__name__)


# Columns the import accepts. Header names are case-insensitive and trimmed.
IMPORT_COLUMNS = {
    "name",
    "phone",
    "email",
    "pan",
    "gstin",
    "client_type",
    "services",
    "address",
    "city",
    "state",
    "pincode",
    "notes",
}

MAX_IMPORT_ROWS = 5000


class ClientService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ClientRepository(db)
        self.tenant_repo = TenantRepository(db)

    def create(self, tenant_id: str, payload: ClientCreate) -> Client:
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        if self.repo.get_by_phone(tenant_id, payload.phone):
            raise ConflictError(f"Client with phone '{payload.phone}' already exists")

        if payload.pan and self.repo.get_by_pan(tenant_id, payload.pan):
            raise ConflictError(f"Client with PAN '{payload.pan}' already exists")

        client = Client(
            tenant_id=tenant_id,
            name=payload.name,
            phone=payload.phone,
            email=payload.email,
            pan=payload.pan,
            gstin=payload.gstin,
            client_type=payload.client_type.value,
            services=payload.services,
            address=payload.address,
            city=payload.city,
            state=payload.state,
            pincode=payload.pincode,
            notes=payload.notes,
        )
        client = self.repo.add(client)
        self.db.commit()
        logger.info("client_created", tenant_id=tenant_id, client_id=client.id)
        return client

    def get(self, tenant_id: str, client_id: str) -> Client:
        client = self.repo.get_by_id(tenant_id, client_id)
        if not client:
            raise NotFoundError(f"Client '{client_id}' not found")
        return client

    def list_clients(
        self,
        tenant_id: str,
        *,
        search: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Client], int]:
        return self.repo.list_for_tenant(
            tenant_id, search=search, limit=limit, offset=offset
        )

    def update(self, tenant_id: str, client_id: str, payload: ClientUpdate) -> Client:
        client = self.get(tenant_id, client_id)
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(client, key, value)
        client = self.repo.update(client)
        self.db.commit()
        logger.info("client_updated", client_id=client.id, fields=list(updates.keys()))
        return client

    def delete(self, tenant_id: str, client_id: str) -> None:
        client = self.get(tenant_id, client_id)
        self.repo.delete(client)
        self.db.commit()
        logger.info("client_deleted", tenant_id=tenant_id, client_id=client_id)

    def import_csv(self, tenant_id: str, file: IO[bytes]) -> ClientImportResult:
        """
        Import clients from a CSV file. Atomic: commits only if at least one
        row was created. Bad rows are reported per-row and skipped; the rest
        are inserted.

        Conflict rules:
          - phone already exists in DB (or earlier in the same file) → skip
          - PAN already exists in DB (or earlier in the same file) → skip
        """
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        # Decode the upload — be lenient about BOMs and Windows line endings.
        raw = file.read()
        if isinstance(raw, bytes):
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("latin-1")
        else:
            text = raw

        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            return ClientImportResult(
                total_rows=0,
                created=0,
                skipped=0,
                errors=[ImportRowError(row=0, message="CSV is empty or missing header")],
            )

        # Normalize headers (lowercase, strip). Unknown columns are ignored.
        normalized_headers = [(h or "").strip().lower() for h in reader.fieldnames]
        if "name" not in normalized_headers or "phone" not in normalized_headers:
            return ClientImportResult(
                total_rows=0,
                created=0,
                skipped=0,
                errors=[
                    ImportRowError(
                        row=0,
                        message="CSV must contain at least 'name' and 'phone' columns",
                    )
                ],
            )

        errors: list[ImportRowError] = []
        # Parallel lists: candidate[i] was sourced from row_numbers[i].
        candidates: list[ClientCreate] = []
        row_numbers: list[int] = []
        seen_phones: set[str] = set()
        seen_pans: set[str] = set()
        total_rows = 0

        for idx, raw_row in enumerate(reader, start=2):  # row 1 is header
            total_rows += 1
            if total_rows > MAX_IMPORT_ROWS:
                errors.append(
                    ImportRowError(
                        row=idx,
                        message=f"Import limited to {MAX_IMPORT_ROWS} rows per file",
                    )
                )
                break

            row = self._normalize_row(raw_row)
            if not any(row.values()):
                continue  # skip blank lines silently

            try:
                payload = self._row_to_create(row)
            except PydanticValidationError as exc:
                for err in exc.errors():
                    field = ".".join(str(p) for p in err["loc"]) or None
                    errors.append(ImportRowError(row=idx, field=field, message=err["msg"]))
                continue
            except ValueError as exc:
                errors.append(ImportRowError(row=idx, message=str(exc)))
                continue

            if payload.phone in seen_phones:
                errors.append(
                    ImportRowError(
                        row=idx,
                        field="phone",
                        message=f"duplicate phone '{payload.phone}' earlier in file",
                    )
                )
                continue
            seen_phones.add(payload.phone)

            if payload.pan:
                if payload.pan in seen_pans:
                    errors.append(
                        ImportRowError(
                            row=idx,
                            field="pan",
                            message=f"duplicate PAN '{payload.pan}' earlier in file",
                        )
                    )
                    continue
                seen_pans.add(payload.pan)

            candidates.append(payload)
            row_numbers.append(idx)

        # One round-trip each to find pre-existing phones/PANs in this tenant.
        existing_phones = self.repo.existing_phones(
            tenant_id, [c.phone for c in candidates]
        )
        existing_pans = self.repo.existing_pans(
            tenant_id, [c.pan for c in candidates if c.pan]
        )

        clients_to_insert: list[Client] = []
        for payload, row_no in zip(candidates, row_numbers, strict=True):
            if payload.phone in existing_phones:
                errors.append(
                    ImportRowError(
                        row=row_no,
                        field="phone",
                        message=f"phone '{payload.phone}' already exists",
                    )
                )
                continue
            if payload.pan and payload.pan in existing_pans:
                errors.append(
                    ImportRowError(
                        row=row_no,
                        field="pan",
                        message=f"PAN '{payload.pan}' already exists",
                    )
                )
                continue

            clients_to_insert.append(
                Client(
                    tenant_id=tenant_id,
                    name=payload.name,
                    phone=payload.phone,
                    email=payload.email,
                    pan=payload.pan,
                    gstin=payload.gstin,
                    client_type=payload.client_type.value,
                    services=payload.services,
                    address=payload.address,
                    city=payload.city,
                    state=payload.state,
                    pincode=payload.pincode,
                    notes=payload.notes,
                )
            )

        if clients_to_insert:
            self.repo.bulk_add(clients_to_insert)
            self.db.commit()
        else:
            self.db.rollback()

        created = len(clients_to_insert)
        skipped = total_rows - created
        logger.info(
            "clients_imported",
            tenant_id=tenant_id,
            total_rows=total_rows,
            created=created,
            skipped=skipped,
            errors=len(errors),
        )

        return ClientImportResult(
            total_rows=total_rows,
            created=created,
            skipped=skipped,
            errors=errors,
        )

    @staticmethod
    def _normalize_row(raw_row: dict[str | None, str | None]) -> dict[str, str]:
        """Lowercase keys, strip whitespace, drop unknown columns and None values."""
        out: dict[str, str] = {}
        for key, value in raw_row.items():
            if key is None:
                continue
            k = key.strip().lower()
            if k not in IMPORT_COLUMNS:
                continue
            out[k] = (value or "").strip()
        return out

    @staticmethod
    def _row_to_create(row: dict[str, str]) -> ClientCreate:
        data: dict[str, object] = {}

        for key in ("name", "phone"):
            if not row.get(key):
                raise ValueError(f"'{key}' is required")
            data[key] = row[key]

        # Optional scalar fields — only include when non-empty so Pydantic
        # treats them as unset (skips EmailStr validation on blanks, etc).
        for key in ("email", "pan", "gstin", "address", "city", "state", "pincode", "notes"):
            value = row.get(key)
            if value:
                data[key] = value

        client_type = row.get("client_type")
        if client_type:
            data["client_type"] = client_type.lower()

        services_raw = row.get("services")
        if services_raw:
            data["services"] = [s.strip().lower() for s in services_raw.split(",") if s.strip()]

        return ClientCreate(**data)
