"""HTTP routes for the deadline engine."""

from datetime import date

from fastapi import APIRouter, Query
from fastapi import status as http_status

from core.dependencies import CurrentTenantId, DbSession
from modules.deadline_engine.models import DeadlineCategory, DeadlineStatus
from modules.deadline_engine.schemas import (
    ClientDeadlineCreate,
    ClientDeadlineListResponse,
    ClientDeadlineRead,
    ClientDeadlineUpdate,
    DeadlineGenerateRequest,
    DeadlineGenerateResponse,
    DeadlineTemplateCreate,
    DeadlineTemplateListResponse,
    DeadlineTemplateRead,
    DeadlineTemplateUpdate,
)
from modules.deadline_engine.service import ClientDeadlineService, DeadlineTemplateService

router = APIRouter(tags=["deadline_engine"])

_templates = APIRouter(prefix="/deadline-templates")
_deadlines = APIRouter(prefix="/deadlines")


# ── Templates ────────────────────────────────────────────────────────────────

@_templates.post(
    "/seed-defaults",
    summary="Seed default Indian tax deadlines for this tenant (idempotent)",
)
def seed_defaults(db: DbSession, tenant_id: CurrentTenantId) -> dict:
    count = DeadlineTemplateService(db).seed_defaults(tenant_id)
    msg = f"Seeded {count} templates" if count else "Already seeded — nothing added"
    return {"seeded": count, "message": msg}


@_templates.post("", response_model=DeadlineTemplateRead, status_code=http_status.HTTP_201_CREATED)
def create_template(
    payload: DeadlineTemplateCreate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> DeadlineTemplateRead:
    template = DeadlineTemplateService(db).create(tenant_id, payload)
    return DeadlineTemplateRead.model_validate(template)


@_templates.get("", response_model=DeadlineTemplateListResponse)
def list_templates(
    db: DbSession,
    tenant_id: CurrentTenantId,
    category: DeadlineCategory | None = Query(None, description="Filter by category"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> DeadlineTemplateListResponse:
    items, total = DeadlineTemplateService(db).list_templates(
        tenant_id,
        category=category.value if category else None,
        limit=limit,
        offset=offset,
    )
    return DeadlineTemplateListResponse(
        items=[DeadlineTemplateRead.model_validate(t) for t in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@_templates.get("/{template_id}", response_model=DeadlineTemplateRead)
def get_template(
    template_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> DeadlineTemplateRead:
    template = DeadlineTemplateService(db).get(tenant_id, template_id)
    return DeadlineTemplateRead.model_validate(template)


@_templates.patch("/{template_id}", response_model=DeadlineTemplateRead)
def update_template(
    template_id: str,
    payload: DeadlineTemplateUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> DeadlineTemplateRead:
    template = DeadlineTemplateService(db).update(tenant_id, template_id, payload)
    return DeadlineTemplateRead.model_validate(template)


@_templates.delete("/{template_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> None:
    DeadlineTemplateService(db).delete(tenant_id, template_id)


# ── Client Deadlines ─────────────────────────────────────────────────────────

@_deadlines.post(
    "/generate",
    response_model=DeadlineGenerateResponse,
    summary="Materialise seeded system templates into client deadlines for a fiscal year",
)
def generate_deadlines(
    payload: DeadlineGenerateRequest,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> DeadlineGenerateResponse:
    result = ClientDeadlineService(db).generate_for_fiscal_year(
        tenant_id,
        payload.fiscal_year,
        client_ids=payload.client_ids,
    )
    return DeadlineGenerateResponse(**result)


@_deadlines.post("", response_model=ClientDeadlineRead, status_code=http_status.HTTP_201_CREATED)
def create_deadline(
    payload: ClientDeadlineCreate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> ClientDeadlineRead:
    deadline = ClientDeadlineService(db).create(tenant_id, payload)
    return ClientDeadlineRead.model_validate(deadline)


@_deadlines.get("", response_model=ClientDeadlineListResponse)
def list_deadlines(
    db: DbSession,
    tenant_id: CurrentTenantId,
    client_id: str | None = Query(None, description="Filter by client ID"),
    deadline_status: DeadlineStatus | None = Query(None, alias="status"),
    category: DeadlineCategory | None = Query(None),
    due_before: date | None = Query(None, description="Due on or before this date"),
    due_after: date | None = Query(None, description="Due on or after this date"),
    limit: int = Query(50, ge=1, le=2000),
    offset: int = Query(0, ge=0),
) -> ClientDeadlineListResponse:
    items, total = ClientDeadlineService(db).list_deadlines(
        tenant_id,
        client_id=client_id,
        status=deadline_status.value if deadline_status else None,
        category=category.value if category else None,
        due_before=due_before,
        due_after=due_after,
        limit=limit,
        offset=offset,
    )
    return ClientDeadlineListResponse(
        items=[ClientDeadlineRead.model_validate(d) for d in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@_deadlines.get("/{deadline_id}", response_model=ClientDeadlineRead)
def get_deadline(
    deadline_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> ClientDeadlineRead:
    deadline = ClientDeadlineService(db).get(tenant_id, deadline_id)
    return ClientDeadlineRead.model_validate(deadline)


@_deadlines.patch("/{deadline_id}", response_model=ClientDeadlineRead)
def update_deadline(
    deadline_id: str,
    payload: ClientDeadlineUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> ClientDeadlineRead:
    deadline = ClientDeadlineService(db).update(tenant_id, deadline_id, payload)
    return ClientDeadlineRead.model_validate(deadline)


@_deadlines.post(
    "/{deadline_id}/complete",
    response_model=ClientDeadlineRead,
    summary="Mark a deadline as completed",
)
def mark_complete(
    deadline_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> ClientDeadlineRead:
    deadline = ClientDeadlineService(db).mark_complete(tenant_id, deadline_id)
    return ClientDeadlineRead.model_validate(deadline)


@_deadlines.post(
    "/{deadline_id}/waive",
    response_model=ClientDeadlineRead,
    summary="Waive a deadline (mark as not applicable)",
)
def waive_deadline(
    deadline_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> ClientDeadlineRead:
    deadline = ClientDeadlineService(db).waive(tenant_id, deadline_id)
    return ClientDeadlineRead.model_validate(deadline)


@_deadlines.delete("/{deadline_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_deadline(
    deadline_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> None:
    ClientDeadlineService(db).delete(tenant_id, deadline_id)


router.include_router(_templates)
router.include_router(_deadlines)
