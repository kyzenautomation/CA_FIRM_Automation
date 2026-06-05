"""
AI Brain — Claude API integration for query answering, document analysis, advisory.

Status: not yet built.

Planned files:
    schemas.py           — Pydantic models for AI requests/responses
    prompts/             — System prompts and templates (versioned)
    rag/
        embeddings.py    — Embedding generation
        vector_store.py  — ChromaDB wrapper for tax law knowledge base
        retriever.py     — Semantic search
    service.py           — High-level AI operations (answer_query, validate_document, etc.)
    router.py            — REST API
    module.py            — ModuleDefinition

Uses ANTHROPIC_API_KEY from .env. Claude Haiku for fast queries, Sonnet for complex reasoning.
"""
