"""
Seed development data — one demo CA firm + a few sample clients.

Usage: python -m scripts.seed_dev_data

Idempotent: safe to run multiple times. Skips records that already exist.
"""

from core.database import SessionLocal
from core.exceptions import ConflictError
from core.logging import configure_logging, get_logger
from modules.client_manager.schemas import ClientCreate
from modules.client_manager.service import ClientService
from modules.tenants.schemas import TenantCreate
from modules.tenants.service import TenantService

configure_logging()
logger = get_logger(__name__)


SAMPLE_CLIENTS = [
    {"name": "Rakesh Mehta", "phone": "9876543210", "client_type": "individual"},
    {"name": "Sharma Traders", "phone": "9876543211", "client_type": "proprietorship"},
    {"name": "Patel Industries Pvt Ltd", "phone": "9876543212", "client_type": "private_limited"},
    {"name": "Modi & Co LLP", "phone": "9876543213", "client_type": "llp"},
]


def main() -> None:
    db = SessionLocal()
    try:
        tenant_svc = TenantService(db)
        client_svc = ClientService(db)

        try:
            tenant = tenant_svc.create(
                TenantCreate(
                    name="Demo CA Firm",
                    subdomain="demo",
                    contact_email="demo@kyzen.dev",
                )
            )
            logger.info("seeded_tenant", tenant_id=tenant.id)
        except ConflictError:
            tenant = tenant_svc.get_by_subdomain("demo")
            logger.info("tenant_already_exists", tenant_id=tenant.id)

        for sample in SAMPLE_CLIENTS:
            try:
                client = client_svc.create(tenant.id, ClientCreate(**sample))
                logger.info("seeded_client", client_id=client.id, name=client.name)
            except ConflictError:
                logger.info("client_already_exists", phone=sample["phone"])

        logger.info("seed_complete", tenant_id=tenant.id)
        print(f"\n✓ Seed complete. Use this header in API calls:\n  X-Tenant-ID: {tenant.id}\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
