"""
Omni-Bridge AI — FastAPI Application Entry Point
Initializes the API server with CORS, routes, and LangGraph agent.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import health, translate, validate, conflict


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — runs on startup and shutdown."""
    # Startup
    print("=" * 60)
    print("  [BRIDGE] Omni-Bridge AI -- Starting Up")
    print("=" * 60)
    print(f"  LLM Available : {settings.llm_available}")
    if settings.llm_available:
        print(f"  LLM Model     : {settings.groq_model}")
    else:
        print("  LLM Model     : FUZZY FALLBACK (no API key)")
    print(f"  Threshold     : {settings.confidence_threshold:.0%}")
    print(f"  Mock API URL  : {settings.mock_api_url}")
    print("=" * 60)

    # Pre-import the graph to verify it compiles
    from app.agent.graph import translation_graph  # noqa: F401
    print("  [OK] LangGraph translation pipeline compiled successfully")
    print("=" * 60)

    yield

    # Shutdown
    print("  [BRIDGE] Omni-Bridge AI -- Shutting Down")


# ─── Create FastAPI App ──────────────────────────────────────────────

app = FastAPI(
    title="Omni-Bridge AI",
    description=(
        "Intelligent agentic middleware for two-way interoperability "
        "between Single Window Systems and Legacy Department Systems. "
        "Uses LangGraph for semantic schema translation with "
        "human-in-the-loop validation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ─── CORS Middleware ─────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Dev mode — restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Register Routes ────────────────────────────────────────────────

app.include_router(health.router)
app.include_router(translate.router)
app.include_router(validate.router)
app.include_router(conflict.router)


# ─── Root Redirect ──────────────────────────────────────────────────

@app.get("/", tags=["Root"])
async def root():
    """API root — returns service info and available endpoints."""
    return {
        "service": "Omni-Bridge AI",
        "version": "1.0.0",
        "description": "Agentic middleware for government system interoperability",
        "endpoints": {
            "health": "/health",
            "translate_schema": "POST /api/translate/schema",
            "translate_data": "POST /api/translate/data",
            "list_mappings": "GET /api/translate/mappings",
            "validation_queue": "GET /api/validate/queue",
            "validation_action": "POST /api/validate/action",
            "validation_stats": "GET /api/validate/stats",
            "conflict_resolve": "POST /api/conflict/resolve",
            "conflict_log": "GET /api/conflict/log",
            "docs": "/docs",
        },
    }
