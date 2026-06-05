# Kyzen Automation

Multi-tenant SaaS automation platform for Indian CA firms.

## Architecture

```
core/                 Shared infra: config, DB, Redis, module registry, security
modules/              Pluggable feature modules (each can be turned on/off via .env)
  tenants/            CA firm registry (foundational, always on)
  client_manager/     CRUD for CA firm's clients
  deadline_engine/    Indian tax compliance calendar + reminders [TODO]
  whatsapp_engine/    WhatsApp messaging via Evolution / Meta API [TODO]
  ai_brain/           Claude API + RAG over Indian tax law [TODO]
  document_vault/     Google Drive integration [TODO]
  billing/            Razorpay + invoice generation + Tally push [TODO]
api/                  FastAPI app — mounts enabled modules
workers/              APScheduler background jobs
scripts/              CLI utilities (init_db, seed_dev_data)
alembic/              Database migrations
tests/                Integration tests (each module has its own unit tests)
data/                 Local SQLite DB lives here (gitignored)
```

### Module pattern

Every module follows the same shape:

```
modules/<name>/
  __init__.py
  module.py          ModuleDefinition — registers with core.module_registry
  models.py          SQLAlchemy ORM
  schemas.py         Pydantic (request/response)
  repository.py      Pure DB queries — no business logic
  service.py         Business logic — calls repository
  router.py          HTTP endpoints — calls service
  tests/             Unit tests for service
```

This separation keeps SQL out of routes, makes services testable without HTTP,
and lets you reuse business logic from CLI scripts and background workers.

## Quick start (local, zero external dependencies)

### 1. Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate                  # Windows
# source venv/bin/activate              # macOS / Linux
```

### 2. Install dependencies

```bash
pip install -r requirements-dev.txt
```

### 3. Configure environment

```bash
copy .env.example .env                  # Windows
# cp .env.example .env                  # macOS / Linux
```

The defaults work for local dev:
- `DATABASE_URL=sqlite:///./data/kyzen_local.db` — no DB server needed
- `REDIS_MODE=fake` — no Redis server needed
- Only `tenants`, `auth`, `client_manager` modules enabled

### 4. Initialize the database

```bash
python -m scripts.init_db
python -m scripts.seed_dev_data       # creates demo tenant + sample clients
```

### 5. Run the API

```bash
uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API docs.

### 6. Try it

The seed script prints a tenant ID. Use it in the `X-Tenant-ID` header:

```bash
curl -H "X-Tenant-ID: <tenant-id-from-seed>" http://127.0.0.1:8000/api/v1/clients
```

## Run tests

```bash
pytest                                  # all tests
pytest modules/tenants/tests            # one module
pytest -v --cov=modules                 # with coverage
```

## Database migrations

After modifying any `models.py`:

```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

Always inspect the generated migration before running it — autogenerate isn't perfect.

## Turning modules on/off

Edit `.env`:

```env
MODULE_DEADLINE_ENGINE=true
MODULE_WHATSAPP=true
```

Restart the API. Disabled modules are not loaded — their routes don't exist
and their startup hooks don't run.

## Adding a new module

1. Create `modules/<name>/` with the standard files (copy `client_manager` as template).
2. Create `module.py` exporting a `ModuleDefinition`.
3. Add `MODULE_<NAME>=true` to `.env` and add the matching field to `core/config.py`.
4. Register the module path in `core/module_registry.py::discover_modules`.
5. Add the model imports to `core/_model_registry.py`.
6. Generate a migration with `alembic revision --autogenerate`.

## Going to production

Switch these in `.env`:

```env
APP_ENV=production
DEBUG=false
SECRET_KEY=<long random string>
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/kyzen
REDIS_MODE=real
REDIS_URL=redis://host:6379/0
```

Run with multiple workers:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Run scheduler in a separate process:

```bash
python -m workers.scheduler
```

## Where to build next

The roadmap from `kyzen_product_roadmap.html`:

1. **Deadline Engine** (months 1–2) — pre-seed Indian tax deadlines, daily scheduler
2. **WhatsApp Engine** (months 1–2) — Evolution API integration, mock provider for tests
3. **Document Vault** (months 2–3) — Google Drive OAuth, per-client folders
4. **AI Brain** (months 3–4) — Claude API for query answering and document validation
5. **Billing** (months 5–6) — Razorpay subscriptions + invoice generation

Each is a self-contained module that follows the `client_manager` template.
