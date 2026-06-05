"""Tests for LocalVaultService — exercises disk I/O against a tmp_path vault."""

from __future__ import annotations

import pytest

from core.config import settings
from core.exceptions import NotFoundError, ValidationError
from modules.client_manager.schemas import ClientCreate
from modules.client_manager.service import ClientService
from modules.local_vault.models import DocumentCategory
from modules.local_vault.schemas import DocumentUpdate
from modules.local_vault.service import LocalVaultService, _slugify
from modules.tenants.schemas import TenantCreate
from modules.tenants.service import TenantService


@pytest.fixture
def vault_root(tmp_path, monkeypatch):
    """Point settings.local_vault_root at a per-test tmp directory."""
    root = tmp_path / "vault"
    monkeypatch.setattr(settings, "local_vault_root", str(root))
    return root


@pytest.fixture
def tenant(db_session):
    return TenantService(db_session).create(
        TenantCreate(name="Sharma Associates", subdomain="sharma", contact_email="t@t.com")
    )


@pytest.fixture
def client(db_session, tenant):
    return ClientService(db_session).create(
        tenant.id,
        ClientCreate(name="Sharma Textiles Pvt Ltd", phone="9876500001"),
    )


def test_slugify_handles_spaces_and_unsafe_chars():
    assert _slugify("Sharma Textiles Pvt Ltd") == "Sharma_Textiles_Pvt_Ltd"
    assert _slugify("a/b\\c:d?e*") == "a_b_c_d_e"
    assert _slugify("   ") == "untitled"
    assert _slugify("..hidden..") == "hidden"


def test_upload_writes_file_to_correct_folder(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"hello world",
        original_filename="GSTR-3B Aug 2025.pdf",
        content_type="application/pdf",
        category=DocumentCategory.GST,
        fiscal_year="2025-26",
        period="August",
    )

    abs_path = svc.absolute_path(doc)
    assert abs_path.is_file()
    assert abs_path.read_bytes() == b"hello world"

    # GST nests by month: <root>/<tenant>/<client>/<fy>/gst/<month>/<file>
    parts = abs_path.relative_to(vault_root).parts
    assert parts[0] == "sharma"
    assert parts[1].startswith("Sharma_Textiles_Pvt_Ltd__") and parts[1].endswith(client.id[:8])
    assert parts[2] == "2025-26"
    assert parts[3] == "gst"
    assert parts[4] == "August"
    assert parts[5].startswith("20") and parts[5].endswith("_GSTR-3B_Aug_2025.pdf")

    # Row reflects the same path
    assert doc.category == "gst"
    assert doc.fiscal_year == "2025-26"
    assert doc.period == "August"
    assert doc.size_bytes == 11
    assert doc.sha256 and len(doc.sha256) == 64


def test_upload_tds_nests_by_quarter(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"tds return",
        original_filename="24Q1.zip",
        category=DocumentCategory.TDS,
        fiscal_year="2025-26",
        period="Q1",
    )
    parts = svc.absolute_path(doc).relative_to(vault_root).parts
    assert parts[2] == "2025-26"
    assert parts[3] == "tds"
    assert parts[4] == "Q1"


def test_upload_other_category_does_not_nest_by_period(db_session, vault_root, tenant, client):
    """Only GST and TDS nest by period — other categories keep period as metadata only."""
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"audit doc",
        original_filename="audit.pdf",
        category=DocumentCategory.AUDIT,
        fiscal_year="2025-26",
        period="Q2",
    )
    parts = svc.absolute_path(doc).relative_to(vault_root).parts
    # File sits directly under the category folder, no period sub-folder.
    assert parts[3] == "audit"
    assert parts[4].endswith("_audit.pdf")
    # Period is still recorded on the row.
    assert doc.period == "Q2"


def test_upload_dedupes_identical_bytes_for_same_client(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    a = svc.upload(tenant.id, client.id, file_bytes=b"same", original_filename="x.pdf")
    b = svc.upload(tenant.id, client.id, file_bytes=b"same", original_filename="x.pdf")
    assert a.id == b.id  # second upload returns the existing row instead of duplicating


def test_upload_kyc_skips_fy_segment(db_session, vault_root, tenant, client):
    """KYC files sit directly under <Client>/KYC/ — no FY folder, since KYC is year-agnostic."""
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"pan card bytes",
        original_filename="PAN.pdf",
        category=DocumentCategory.KYC,
        fiscal_year="2025-26",  # supplied but should be discarded
    )

    parts = svc.absolute_path(doc).relative_to(vault_root).parts
    # <tenant>/<client>/KYC/<file> — no FY, no nested category dir.
    assert parts[2] == "KYC"
    assert parts[3].endswith("_PAN.pdf")
    assert doc.fiscal_year is None
    assert doc.category == "kyc"


def test_update_to_kyc_clears_fiscal_year(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"some doc",
        original_filename="doc.pdf",
        category=DocumentCategory.MISC,
        fiscal_year="2025-26",
    )
    updated = svc.update_metadata(
        tenant.id, doc.id, DocumentUpdate(category=DocumentCategory.KYC)
    )
    new_path = svc.absolute_path(updated)
    assert new_path.is_file()
    assert new_path.relative_to(vault_root).parts[2] == "KYC"
    assert updated.fiscal_year is None


def test_upload_unfiled_when_no_fy(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"data",
        original_filename="invoice.pdf",
        category=DocumentCategory.INVOICES,
    )
    parts = svc.absolute_path(doc).relative_to(vault_root).parts
    assert parts[2] == "_unfiled"
    assert parts[3] == "invoices"


def test_empty_file_rejected(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    with pytest.raises(ValidationError):
        svc.upload(tenant.id, client.id, file_bytes=b"", original_filename="empty.pdf")


def test_oversize_file_rejected(db_session, vault_root, tenant, client, monkeypatch):
    monkeypatch.setattr(settings, "local_vault_max_upload_bytes", 5)
    svc = LocalVaultService(db_session)
    with pytest.raises(ValidationError):
        svc.upload(tenant.id, client.id, file_bytes=b"more than five", original_filename="x.pdf")


def test_list_filters_by_client_and_category(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    other_client = ClientService(db_session).create(
        tenant.id, ClientCreate(name="Patel Pharma", phone="9876500002")
    )

    svc.upload(tenant.id, client.id, file_bytes=b"a", original_filename="a.pdf", category=DocumentCategory.GST)
    svc.upload(tenant.id, client.id, file_bytes=b"b", original_filename="b.pdf", category=DocumentCategory.TDS)
    svc.upload(tenant.id, other_client.id, file_bytes=b"c", original_filename="c.pdf", category=DocumentCategory.GST)

    items, total = svc.list_documents(tenant.id, client_id=client.id)
    assert total == 2
    items, total = svc.list_documents(tenant.id, client_id=client.id, category="gst")
    assert total == 1


def test_tenant_isolation(db_session, vault_root):
    t_svc = TenantService(db_session)
    t1 = t_svc.create(TenantCreate(name="Firm One", subdomain="firmone", contact_email="a@a.com"))
    t2 = t_svc.create(TenantCreate(name="Firm Two", subdomain="firmtwo", contact_email="b@b.com"))

    c_svc = ClientService(db_session)
    c1 = c_svc.create(t1.id, ClientCreate(name="Alpha Co", phone="9111111111"))

    v = LocalVaultService(db_session)
    doc = v.upload(t1.id, c1.id, file_bytes=b"x", original_filename="a.pdf")

    # Tenant 2 cannot read tenant 1's doc, even with the right id
    with pytest.raises(NotFoundError):
        v.get(t2.id, doc.id)


def test_download_returns_bytes(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(tenant.id, client.id, file_bytes=b"download-me", original_filename="d.pdf")
    fetched, payload = svc.read_bytes(tenant.id, doc.id)
    assert fetched.id == doc.id
    assert payload == b"download-me"


def test_update_period_relocates_gst_file(db_session, vault_root, tenant, client):
    """Editing the month on a GST doc should move the file into the new month folder."""
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"gst doc",
        original_filename="r1.pdf",
        category=DocumentCategory.GST,
        fiscal_year="2025-26",
        period="August",
    )
    old_path = svc.absolute_path(doc)
    assert old_path.relative_to(vault_root).parts[4] == "August"

    updated = svc.update_metadata(tenant.id, doc.id, DocumentUpdate(period="September"))
    new_path = svc.absolute_path(updated)
    assert new_path.is_file()
    assert not old_path.exists()
    assert new_path.relative_to(vault_root).parts[4] == "September"
    assert updated.period == "September"


def test_update_metadata_relocates_file_on_disk(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(
        tenant.id, client.id,
        file_bytes=b"hello",
        original_filename="x.pdf",
        category=DocumentCategory.MISC,
        fiscal_year="2024-25",
    )
    old_path = svc.absolute_path(doc)
    assert old_path.is_file()

    updated = svc.update_metadata(
        tenant.id, doc.id,
        DocumentUpdate(category=DocumentCategory.BANK, fiscal_year="2025-26"),
    )
    new_path = svc.absolute_path(updated)
    assert new_path.is_file()
    assert not old_path.exists()
    assert new_path.relative_to(vault_root).parts[2] == "2025-26"
    assert new_path.relative_to(vault_root).parts[3] == "bank"


def test_delete_moves_file_to_trash(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    doc = svc.upload(tenant.id, client.id, file_bytes=b"bye", original_filename="trash.pdf")
    abs_path = svc.absolute_path(doc)
    assert abs_path.is_file()

    svc.delete(tenant.id, doc.id)

    # File no longer at original location
    assert not abs_path.exists()
    # But it's parked in <tenant>/_trash/
    trash_dir = vault_root / "sharma" / "_trash"
    trash_files = list(trash_dir.glob("*trash.pdf"))
    assert len(trash_files) == 1

    # And the row is soft-deleted (get raises NotFoundError)
    with pytest.raises(NotFoundError):
        svc.get(tenant.id, doc.id)


def test_stats(db_session, vault_root, tenant, client):
    svc = LocalVaultService(db_session)
    svc.upload(tenant.id, client.id, file_bytes=b"abc", original_filename="a.pdf", category=DocumentCategory.GST)
    svc.upload(tenant.id, client.id, file_bytes=b"abcdef", original_filename="b.pdf", category=DocumentCategory.GST)
    svc.upload(tenant.id, client.id, file_bytes=b"x", original_filename="c.pdf", category=DocumentCategory.TDS)

    total, size, by_cat = svc.stats(tenant.id)
    assert total == 3
    assert size == 3 + 6 + 1
    assert by_cat == {"gst": 2, "tds": 1}
