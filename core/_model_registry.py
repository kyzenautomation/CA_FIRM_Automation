"""
Central import point for all ORM models.

Alembic and `init_db()` need every model imported so SQLAlchemy's metadata is complete.
Add new module models here when you build them — wrap in try/except so disabled
modules don't break startup if their files are missing.
"""

# Foundational modules — always loaded
from modules.tenants import models as _tenants_models  # noqa: F401

# Feature modules — import only if files exist (gracefully handle module-in-progress)
try:
    from modules.client_manager import models as _client_models  # noqa: F401
except ImportError:
    pass

try:
    from modules.deadline_engine import models as _deadline_models  # noqa: F401
except ImportError:
    pass

try:
    from modules.whatsapp_engine import models as _whatsapp_models  # noqa: F401
except ImportError:
    pass

try:
    from modules.document_vault import models as _document_models  # noqa: F401
except ImportError:
    pass

try:
    from modules.local_vault import models as _local_vault_models  # noqa: F401
except ImportError:
    pass

try:
    from modules.billing import models as _billing_models  # noqa: F401
except ImportError:
    pass
