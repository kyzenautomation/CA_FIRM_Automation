"""
Document Vault — Google Drive integration + per-client document tracking.

Status: not yet built.

Planned files:
    models.py            — Document, DocumentRequest, DocumentStatus
    schemas.py           — Pydantic models
    providers/
        base.py          — abstract StorageProvider interface
        local.py         — local filesystem (dev only)
        google_drive.py  — Google Drive API
        s3.py            — AWS S3 (future)
    service.py           — upload, validate, track status
    repository.py        — DB queries
    router.py            — REST API + OAuth callback
    module.py            — ModuleDefinition

Documents are stored in the provider; only metadata + tracking lives in our DB.
"""
