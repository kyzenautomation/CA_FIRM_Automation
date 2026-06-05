"""
FastAPI dependencies — injected into route handlers via `Depends(...)`.

These are the seams between the framework and your business logic.
Routes ask for what they need; dependencies provide it.
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db_session
from core.exceptions import TenantRequiredError, UnauthorizedError
from core.security import decode_token


def get_db() -> Generator[Session, None, None]:
    yield from get_db_session()


DbSession = Annotated[Session, Depends(get_db)]


def get_current_tenant_id(
    x_tenant_id: Annotated[str | None, Header(alias="X-Tenant-ID")] = None,
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    """
    Resolve tenant from JWT (preferred) or X-Tenant-ID header (dev only).

    In production, the JWT token contains tenant_id — never trust a raw header alone.
    The header is here so you can test endpoints with curl/Postman during development.
    """
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:]
        payload = decode_token(token)
        tenant_id = payload.get("tenant_id")
        if not tenant_id:
            raise UnauthorizedError("Token missing tenant_id")
        return tenant_id

    if x_tenant_id:
        return x_tenant_id

    raise TenantRequiredError("X-Tenant-ID header or Bearer token required")


CurrentTenantId = Annotated[str, Depends(get_current_tenant_id)]


def get_current_user_id(
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(authorization[7:])
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError("Token missing subject")
    return user_id


CurrentUserId = Annotated[str, Depends(get_current_user_id)]
