"""HTTP routes for client management — all tenant-scoped."""

from fastapi import APIRouter, File, Query, UploadFile, status

from core.dependencies import CurrentTenantId, DbSession
from core.exceptions import ValidationError
from modules.client_manager.schemas import (
    ClientCreate,
    ClientImportResult,
    ClientListResponse,
    ClientRead,
    ClientUpdate,
)
from modules.client_manager.service import ClientService

router = APIRouter(prefix="/clients", tags=["clients"])

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def create_client(
    payload: ClientCreate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> ClientRead:
    client = ClientService(db).create(tenant_id, payload)
    return ClientRead.model_validate(client)


@router.get("", response_model=ClientListResponse)
def list_clients(
    db: DbSession,
    tenant_id: CurrentTenantId,
    search: str | None = Query(None, description="Search by name, phone, email, or PAN"),
    limit: int = Query(50, ge=1, le=2000),
    offset: int = Query(0, ge=0),
) -> ClientListResponse:
    items, total = ClientService(db).list_clients(
        tenant_id, search=search, limit=limit, offset=offset
    )
    return ClientListResponse(
        items=[ClientRead.model_validate(c) for c in items],
        total=total,
        limit=limit,
        offset=offset,
    )


# Static paths declared BEFORE /{client_id} so they take precedence.
@router.post("/import", response_model=ClientImportResult, status_code=status.HTTP_200_OK)
async def import_clients_csv(
    db: DbSession,
    tenant_id: CurrentTenantId,
    file: UploadFile = File(..., description="CSV file with client rows"),
) -> ClientImportResult:
    filename = (file.filename or "").lower()
    if not filename.endswith(".csv"):
        raise ValidationError("File must be a .csv")

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise ValidationError(
            f"File exceeds maximum size of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB"
        )

    import io as _io

    return ClientService(db).import_csv(tenant_id, _io.BytesIO(contents))


@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: str, db: DbSession, tenant_id: CurrentTenantId) -> ClientRead:
    client = ClientService(db).get(tenant_id, client_id)
    return ClientRead.model_validate(client)


@router.patch("/{client_id}", response_model=ClientRead)
def update_client(
    client_id: str,
    payload: ClientUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> ClientRead:
    client = ClientService(db).update(tenant_id, client_id, payload)
    return ClientRead.model_validate(client)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: str, db: DbSession, tenant_id: CurrentTenantId) -> None:
    ClientService(db).delete(tenant_id, client_id)
