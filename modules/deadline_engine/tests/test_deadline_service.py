"""Tests for DeadlineTemplateService and ClientDeadlineService."""

from datetime import date, timedelta

import pytest

from core.exceptions import NotFoundError
from modules.client_manager.schemas import ClientCreate
from modules.client_manager.service import ClientService
from modules.deadline_engine.models import DeadlineCategory, DeadlineFrequency, DeadlineStatus
from modules.deadline_engine.schemas import ClientDeadlineCreate, DeadlineTemplateCreate
from modules.deadline_engine.service import ClientDeadlineService, DeadlineTemplateService
from modules.tenants.schemas import TenantCreate
from modules.tenants.service import TenantService


@pytest.fixture
def tenant(db_session):
    return TenantService(db_session).create(
        TenantCreate(name="Test CA Firm", subdomain="testdeadline", contact_email="t@t.com")
    )


@pytest.fixture
def client(db_session, tenant):
    return ClientService(db_session).create(
        tenant.id, ClientCreate(name="Rakesh Mehta", phone="9876543210")
    )


# ── Templates ────────────────────────────────────────────────────────────────

def test_create_template(db_session, tenant):
    svc = DeadlineTemplateService(db_session)
    tmpl = svc.create(
        tenant.id,
        DeadlineTemplateCreate(
            title="GST Monthly Filing",
            category=DeadlineCategory.GST,
            frequency=DeadlineFrequency.MONTHLY,
        ),
    )
    assert tmpl.id
    assert tmpl.tenant_id == tenant.id
    assert tmpl.is_system is False
    assert tmpl.category == DeadlineCategory.GST.value


def test_seed_defaults_creates_templates(db_session, tenant):
    svc = DeadlineTemplateService(db_session)
    count = svc.seed_defaults(tenant.id)
    assert count > 0
    items, total = svc.list_templates(tenant.id)
    assert total == count


def test_seed_defaults_idempotent(db_session, tenant):
    svc = DeadlineTemplateService(db_session)
    first = svc.seed_defaults(tenant.id)
    second = svc.seed_defaults(tenant.id)
    assert first > 0
    assert second == 0  # nothing added on second call


def test_template_not_found(db_session, tenant):
    with pytest.raises(NotFoundError):
        DeadlineTemplateService(db_session).get(tenant.id, "nonexistent-id")


# ── Client Deadlines ─────────────────────────────────────────────────────────

def test_create_deadline(db_session, tenant, client):
    svc = ClientDeadlineService(db_session)
    dl = svc.create(
        tenant.id,
        ClientDeadlineCreate(
            client_id=client.id,
            title="GSTR-3B July",
            category=DeadlineCategory.GST,
            due_date=date(2025, 8, 20),
        ),
    )
    assert dl.id
    assert dl.tenant_id == tenant.id
    assert dl.client_id == client.id
    assert dl.status == DeadlineStatus.PENDING.value


def test_mark_complete_stamps_timestamp(db_session, tenant, client):
    svc = ClientDeadlineService(db_session)
    dl = svc.create(
        tenant.id,
        ClientDeadlineCreate(
            client_id=client.id,
            title="TDS Q1",
            category=DeadlineCategory.TDS,
            due_date=date(2025, 7, 31),
        ),
    )
    completed = svc.mark_complete(tenant.id, dl.id)
    assert completed.status == DeadlineStatus.COMPLETED.value
    assert completed.completed_at is not None


def test_waive_deadline(db_session, tenant, client):
    svc = ClientDeadlineService(db_session)
    dl = svc.create(
        tenant.id,
        ClientDeadlineCreate(
            client_id=client.id,
            title="ESI Payment",
            category=DeadlineCategory.ESI,
            due_date=date(2025, 9, 15),
        ),
    )
    waived = svc.waive(tenant.id, dl.id)
    assert waived.status == DeadlineStatus.WAIVED.value


def test_list_deadlines_filter_by_status(db_session, tenant, client):
    svc = ClientDeadlineService(db_session)
    svc.create(
        tenant.id,
        ClientDeadlineCreate(
            client_id=client.id,
            title="Pending Deadline",
            category=DeadlineCategory.ITR,
            due_date=date(2025, 7, 31),
        ),
    )
    dl2 = svc.create(
        tenant.id,
        ClientDeadlineCreate(
            client_id=client.id,
            title="Completed Deadline",
            category=DeadlineCategory.ITR,
            due_date=date(2025, 8, 31),
        ),
    )
    svc.mark_complete(tenant.id, dl2.id)

    pending, total = svc.list_deadlines(tenant.id, status=DeadlineStatus.PENDING.value)
    assert total == 1
    assert pending[0].title == "Pending Deadline"


def test_deadline_tenant_isolation(db_session):
    t_svc = TenantService(db_session)
    t1 = t_svc.create(TenantCreate(name="T1", subdomain="dl1", contact_email="a@a.com"))
    t2 = t_svc.create(TenantCreate(name="T2", subdomain="dl2", contact_email="b@b.com"))

    c1 = ClientService(db_session).create(
        t1.id, ClientCreate(name="Client A", phone="9111111111")
    )

    dl = ClientDeadlineService(db_session).create(
        t1.id,
        ClientDeadlineCreate(
            client_id=c1.id,
            title="T1 Deadline",
            category=DeadlineCategory.GST,
            due_date=date(2025, 8, 20),
        ),
    )

    with pytest.raises(NotFoundError):
        ClientDeadlineService(db_session).get(t2.id, dl.id)


def test_create_deadline_invalid_client(db_session, tenant):
    with pytest.raises(NotFoundError):
        ClientDeadlineService(db_session).create(
            tenant.id,
            ClientDeadlineCreate(
                client_id="nonexistent-client-id",
                title="Bad Deadline",
                category=DeadlineCategory.GST,
                due_date=date(2025, 8, 20),
            ),
        )


# ── FY generation ─────────────────────────────────────────────────────────────

def test_generate_for_fy_creates_deadlines(db_session, tenant, client):
    """Seeding + generating should materialise dozens of deadlines for the FY."""
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    svc = ClientDeadlineService(db_session)
    result = svc.generate_for_fiscal_year(tenant.id, "2025-26")
    assert result["created"] > 0
    assert result["skipped"] == 0

    items, total = svc.list_deadlines(tenant.id, limit=500)
    assert total == result["created"]

    # Default client is INDIVIDUAL — gets ITR, Advance Tax, GSTR-1/3B/9, TDS rows.
    # PF/ESI and company-only ITR should be filtered out.
    titles = {it.title for it in items}
    assert any("GSTR-3B" in t for t in titles)
    assert any("ITR Filing — Individual" in t for t in titles)
    assert not any("Companies & LLPs" in t for t in titles)
    assert not any(t.startswith("PF Contribution") for t in titles)


def test_generate_is_idempotent(db_session, tenant, client):
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    svc = ClientDeadlineService(db_session)
    first = svc.generate_for_fiscal_year(tenant.id, "2025-26")
    second = svc.generate_for_fiscal_year(tenant.id, "2025-26")
    assert first["created"] > 0
    assert second["created"] == 0
    assert second["skipped"] == first["created"]


def test_generate_monthly_due_dates_are_next_month(db_session, tenant, client):
    """GSTR-3B for April 2025 (FY 2025-26) is due on May 20, 2025."""
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    svc = ClientDeadlineService(db_session)
    svc.generate_for_fiscal_year(tenant.id, "2025-26")

    items, _ = svc.list_deadlines(tenant.id, limit=500)
    apr_3b = [d for d in items if "GSTR-3B" in d.title and "Apr 2025" in d.title]
    assert len(apr_3b) == 1
    assert apr_3b[0].due_date == date(2025, 5, 20)

    mar_3b = [d for d in items if "GSTR-3B" in d.title and "Mar 2026" in d.title]
    assert len(mar_3b) == 1
    # March of FY 2025-26 is due in April of the next year.
    assert mar_3b[0].due_date == date(2026, 4, 20)


def test_generate_tds_quarter_due_dates(db_session, tenant, client):
    """TDS Q4 (Jan-Mar) is due May 31 of the following calendar year."""
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    svc = ClientDeadlineService(db_session)
    svc.generate_for_fiscal_year(tenant.id, "2025-26")
    items, _ = svc.list_deadlines(tenant.id, limit=500)
    q4 = [d for d in items if d.title.startswith("TDS Return — Q4")]
    assert len(q4) == 1
    assert q4[0].due_date == date(2026, 5, 31)


def test_generate_filters_by_entity_type(db_session, tenant):
    """A private_limited client should get PF/ESI/AOC-4 but NOT individual ITR."""
    from modules.client_manager.models import ClientType
    ClientService(db_session).create(
        tenant.id,
        ClientCreate(name="Acme Pvt Ltd", phone="9876511111", client_type=ClientType.PRIVATE_LIMITED),
    )
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    svc = ClientDeadlineService(db_session)
    svc.generate_for_fiscal_year(tenant.id, "2025-26")

    items, _ = svc.list_deadlines(tenant.id, limit=500)
    titles = {d.title for d in items}
    assert any("PF Contribution" in t for t in titles)
    assert any("Companies & LLPs" in t for t in titles)
    assert not any("ITR Filing — Individual" in t for t in titles)


def test_generate_invalid_fy(db_session, tenant, client):
    from core.exceptions import ValidationError
    DeadlineTemplateService(db_session).seed_defaults(tenant.id)
    with pytest.raises(ValidationError):
        ClientDeadlineService(db_session).generate_for_fiscal_year(tenant.id, "bogus")


def test_generate_without_templates_returns_zero(db_session, tenant, client):
    """Calling generate before seeding shouldn't crash — just returns 0/0."""
    result = ClientDeadlineService(db_session).generate_for_fiscal_year(tenant.id, "2025-26")
    assert result["created"] == 0
    assert "seed defaults" in result["message"].lower()
