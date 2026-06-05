"""Tests for ClientService — verifies tenant isolation and validation."""

import io

import pytest

from core.exceptions import ConflictError, NotFoundError
from modules.client_manager.schemas import ClientCreate
from modules.client_manager.service import ClientService
from modules.tenants.schemas import TenantCreate
from modules.tenants.service import TenantService


def _csv_bytes(text: str) -> io.BytesIO:
    return io.BytesIO(text.encode("utf-8"))


@pytest.fixture
def tenant(db_session):
    return TenantService(db_session).create(
        TenantCreate(name="Test CA Firm", subdomain="testfirm", contact_email="t@t.com")
    )


def test_create_client(db_session, tenant):
    service = ClientService(db_session)
    client = service.create(
        tenant.id,
        ClientCreate(name="Mr. Sharma", phone="9876543210"),
    )
    assert client.id
    assert client.tenant_id == tenant.id
    assert client.phone == "9876543210"


def test_duplicate_phone_rejected(db_session, tenant):
    service = ClientService(db_session)
    service.create(tenant.id, ClientCreate(name="Alpha", phone="9000000000"))
    with pytest.raises(ConflictError):
        service.create(tenant.id, ClientCreate(name="Beta", phone="9000000000"))


def test_tenant_isolation(db_session):
    tenants_service = TenantService(db_session)
    t1 = tenants_service.create(TenantCreate(name="Firm One", subdomain="firm1", contact_email="a@a.com"))
    t2 = tenants_service.create(TenantCreate(name="Firm Two", subdomain="firm2", contact_email="b@b.com"))

    clients = ClientService(db_session)
    c1 = clients.create(t1.id, ClientCreate(name="Xena", phone="9000000001"))

    # Tenant 2 cannot see Tenant 1's client
    with pytest.raises(NotFoundError):
        clients.get(t2.id, c1.id)


def test_pan_validation():
    with pytest.raises(ValueError):
        ClientCreate(name="Bad PAN", phone="9999999999", pan="INVALID")


def test_search_filter(db_session, tenant):
    service = ClientService(db_session)
    service.create(tenant.id, ClientCreate(name="Rakesh Mehta", phone="9111111111"))
    service.create(tenant.id, ClientCreate(name="Priya Shah", phone="9222222222"))

    items, total = service.list_clients(tenant.id, search="rakesh")
    assert total == 1
    assert items[0].name == "Rakesh Mehta"


# ---------------------------------------------------------------------------
# CSV import
# ---------------------------------------------------------------------------


def test_import_csv_happy_path(db_session, tenant):
    service = ClientService(db_session)
    csv_text = (
        "name,phone,email,pan,client_type,services\n"
        "Rakesh Mehta,9876543210,r@x.com,ABCDE1234F,individual,itr\n"
        "Patel Industries Pvt Ltd,9876543211,,XYZAB5678C,private_limited,\"gst,itr,roc\"\n"
    )
    result = service.import_csv(tenant.id, _csv_bytes(csv_text))

    assert result.total_rows == 2
    assert result.created == 2
    assert result.skipped == 0
    assert result.errors == []

    items, total = service.list_clients(tenant.id)
    assert total == 2
    names = {c.name for c in items}
    assert names == {"Rakesh Mehta", "Patel Industries Pvt Ltd"}


def test_import_csv_skips_duplicate_phone_within_file(db_session, tenant):
    service = ClientService(db_session)
    csv_text = (
        "name,phone\n"
        "Alpha,9000000000\n"
        "Beta,9000000000\n"
    )
    result = service.import_csv(tenant.id, _csv_bytes(csv_text))

    assert result.total_rows == 2
    assert result.created == 1
    assert result.skipped == 1
    assert len(result.errors) == 1
    assert result.errors[0].row == 3
    assert result.errors[0].field == "phone"


def test_import_csv_skips_existing_phone(db_session, tenant):
    service = ClientService(db_session)
    service.create(tenant.id, ClientCreate(name="Existing", phone="9000000001"))

    csv_text = (
        "name,phone\n"
        "Newbie,9000000001\n"
        "Fresh,9000000002\n"
    )
    result = service.import_csv(tenant.id, _csv_bytes(csv_text))

    assert result.created == 1
    assert result.skipped == 1
    assert any(e.field == "phone" and "already exists" in e.message for e in result.errors)


def test_import_csv_reports_invalid_pan(db_session, tenant):
    service = ClientService(db_session)
    csv_text = (
        "name,phone,pan\n"
        "Bad PAN,9000000003,NOTAPAN\n"
        "Good,9000000004,ABCDE1234F\n"
    )
    result = service.import_csv(tenant.id, _csv_bytes(csv_text))

    assert result.created == 1
    assert result.skipped == 1
    assert any(e.row == 2 and e.field and "pan" in e.field for e in result.errors)


def test_import_csv_missing_required_columns(db_session, tenant):
    service = ClientService(db_session)
    result = service.import_csv(tenant.id, _csv_bytes("email,city\nx@x.com,Pune\n"))

    assert result.created == 0
    assert result.errors and "name" in result.errors[0].message.lower()


def test_import_csv_tolerates_bom_and_case_in_headers(db_session, tenant):
    service = ClientService(db_session)
    # UTF-8 BOM + mixed-case headers
    csv_text = "﻿Name,Phone,Client_Type\nRavi,9000000005,INDIVIDUAL\n"
    result = service.import_csv(tenant.id, _csv_bytes(csv_text))

    assert result.created == 1
    assert result.errors == []
