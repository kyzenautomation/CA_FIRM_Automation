"""HTTP routes for the local vault — all tenant-scoped."""

from urllib.parse import quote

from fastapi import APIRouter, File, Form, Query, UploadFile
from fastapi import status as http_status
from fastapi.responses import Response

from core.dependencies import CurrentTenantId, DbSession
from modules.local_vault.models import DocumentCategory
from modules.local_vault.schemas import (
    DocumentListResponse,
    DocumentRead,
    DocumentUpdate,
    VaultStats,
)
from modules.local_vault.service import LocalVaultService

router = APIRouter(prefix="/local-vault", tags=["local_vault"])


@router.post(
    "/upload",
    response_model=DocumentRead,
    status_code=http_status.HTTP_201_CREATED,
    summary="Upload a file for a client (multipart/form-data)",
)
async def upload_document(
    db: DbSession,
    tenant_id: CurrentTenantId,
    client_id: str = Form(..., description="Target client UUID"),
    file: UploadFile = File(...),
    category: DocumentCategory = Form(DocumentCategory.MISC),
    fiscal_year: str | None = Form(None, description="e.g. 2025-26"),
    period: str | None = Form(None, description="e.g. Aug 2025, Q2"),
    notes: str | None = Form(None),
) -> DocumentRead:
    raw = await file.read()
    doc = LocalVaultService(db).upload(
        tenant_id,
        client_id,
        file_bytes=raw,
        original_filename=file.filename or "file",
        content_type=file.content_type,
        category=category,
        fiscal_year=fiscal_year,
        period=period,
        notes=notes,
    )
    return DocumentRead.model_validate(doc)


@router.get("", response_model=DocumentListResponse)
def list_documents(
    db: DbSession,
    tenant_id: CurrentTenantId,
    client_id: str | None = Query(None),
    category: DocumentCategory | None = Query(None),
    fiscal_year: str | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=2000),
    offset: int = Query(0, ge=0),
) -> DocumentListResponse:
    items, total = LocalVaultService(db).list_documents(
        tenant_id,
        client_id=client_id,
        category=category.value if category else None,
        fiscal_year=fiscal_year,
        search=search,
        limit=limit,
        offset=offset,
    )
    return DocumentListResponse(
        items=[DocumentRead.model_validate(d) for d in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/stats", response_model=VaultStats)
def vault_stats(db: DbSession, tenant_id: CurrentTenantId) -> VaultStats:
    svc = LocalVaultService(db)
    total, size, by_cat = svc.stats(tenant_id)
    return VaultStats(
        total_documents=total,
        total_size_bytes=size,
        by_category=by_cat,
        vault_root=str(svc.vault_root),
    )


@router.get("/{doc_id}", response_model=DocumentRead)
def get_document(doc_id: str, db: DbSession, tenant_id: CurrentTenantId) -> DocumentRead:
    doc = LocalVaultService(db).get(tenant_id, doc_id)
    return DocumentRead.model_validate(doc)


@router.patch("/{doc_id}", response_model=DocumentRead)
def update_document(
    doc_id: str,
    payload: DocumentUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> DocumentRead:
    doc = LocalVaultService(db).update_metadata(tenant_id, doc_id, payload)
    return DocumentRead.model_validate(doc)


@router.get(
    "/{doc_id}/download",
    summary="Stream the file bytes back as the original filename",
    responses={200: {"content": {"application/octet-stream": {}}}},
)
def download_document(
    doc_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> Response:
    doc, payload = LocalVaultService(db).read_bytes(tenant_id, doc_id)
    safe_name = quote(doc.original_filename)
    return Response(
        content=payload,
        media_type=doc.content_type or "application/octet-stream",
        headers={
            # Both filename and filename* per RFC 5987 so non-ASCII names work everywhere.
            "Content-Disposition": (
                f'attachment; filename="{doc.original_filename}"; '
                f"filename*=UTF-8''{safe_name}"
            ),
            "Content-Length": str(doc.size_bytes),
        },
    )


@router.delete("/{doc_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: str, db: DbSession, tenant_id: CurrentTenantId) -> None:
    LocalVaultService(db).delete(tenant_id, doc_id)
