"""Unit tests for TenantService — example test pattern other modules can copy."""

import pytest

from core.exceptions import ConflictError, NotFoundError
from modules.tenants.schemas import TenantCreate, TenantUpdate
from modules.tenants.service import TenantService


def test_create_tenant(db_session):
    service = TenantService(db_session)
    payload = TenantCreate(
        name="Mehta & Associates",
        subdomain="mehta",
        contact_email="info@mehta.com",
    )
    tenant = service.create(payload)

    assert tenant.id
    assert tenant.subdomain == "mehta"
    assert tenant.name == "Mehta & Associates"


def test_create_duplicate_subdomain_fails(db_session):
    service = TenantService(db_session)
    payload = TenantCreate(name="Acme Firm", subdomain="acme", contact_email="a@a.com")
    service.create(payload)

    with pytest.raises(ConflictError):
        service.create(payload)


def test_get_nonexistent_tenant(db_session):
    service = TenantService(db_session)
    with pytest.raises(NotFoundError):
        service.get("nonexistent-id")


def test_update_tenant(db_session):
    service = TenantService(db_session)
    tenant = service.create(
        TenantCreate(name="Old", subdomain="old", contact_email="o@o.com")
    )
    updated = service.update(tenant.id, TenantUpdate(name="New Name", is_onboarded=True))

    assert updated.name == "New Name"
    assert updated.is_onboarded is True


def test_soft_delete(db_session):
    service = TenantService(db_session)
    tenant = service.create(
        TenantCreate(name="Bye", subdomain="bye", contact_email="b@b.com")
    )
    service.delete(tenant.id)

    with pytest.raises(NotFoundError):
        service.get(tenant.id)
