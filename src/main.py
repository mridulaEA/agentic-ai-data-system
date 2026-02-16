"""FastAPI application factory with lifespan management."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.agents.cashapp_agent import CashAppAgent
from src.agents.registry import AgentRegistry
from src.api.routes_connectors import router as connectors_router
from src.api.routes_schemas import router as schemas_router
from src.api.routes_mappings import router as mappings_router
from src.api.routes_knowledge import router as knowledge_router
from src.api.routes_agents import router as agents_router
from src.api.routes_quality import router as quality_router
from src.api.routes_pipeline import router as pipeline_router
from src.api.routes_jobs import router as jobs_router
from src.api.routes_governance import router as governance_router
from src.config import get_settings
from src.knowledge.graph_store import GraphStore
from src.knowledge.hybrid_retriever import HybridRetriever
from src.knowledge.indexer import Indexer
from src.knowledge.sparse_store import SparseStore
from src.knowledge.vector_store import VectorStore
from src.persistence.database import init_db
from src.persistence.repositories import seed_default_patterns

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

FRONTEND_DIR = Path(__file__).parent / "frontend"
templates = Jinja2Templates(directory=str(FRONTEND_DIR / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize all components on startup."""
    settings = get_settings()
    logger.info("Initializing Agentic AI Data System...")

    # Database
    init_db()
    seed_default_patterns()
    logger.info("SQLite initialized (with governance tables and default patterns)")

    # Knowledge base stores
    vector_store = VectorStore()
    vector_store.initialize()
    graph_store = GraphStore()
    graph_store.initialize()
    sparse_store = SparseStore()

    retriever = HybridRetriever(vector_store, graph_store, sparse_store)
    indexer = Indexer(vector_store, graph_store, sparse_store)

    # Agent registry
    agent_registry = AgentRegistry()
    agent_registry.register(CashAppAgent(retriever))

    # Store in app state
    app.state.vector_store = vector_store
    app.state.graph_store = graph_store
    app.state.sparse_store = sparse_store
    app.state.retriever = retriever
    app.state.indexer = indexer
    app.state.agent_registry = agent_registry

    logger.info("All components initialized. LLM provider: %s", settings.llm_provider)

    yield

    # Shutdown
    logger.info("Shutting down...")
    graph_store.persist()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Agentic AI Data System",
        description="AI-powered data integration, normalization, and analysis platform",
        version="0.1.0",
        lifespan=lifespan,
    )

    settings = get_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    app.include_router(connectors_router, prefix="/api")
    app.include_router(schemas_router, prefix="/api")
    app.include_router(mappings_router, prefix="/api")
    app.include_router(knowledge_router, prefix="/api")
    app.include_router(agents_router, prefix="/api")
    app.include_router(quality_router, prefix="/api")
    app.include_router(pipeline_router, prefix="/api")
    app.include_router(jobs_router, prefix="/api")
    app.include_router(governance_router, prefix="/api")

    # Health endpoint
    @app.get("/api/health")
    def health():
        return {"status": "ok", "version": "0.1.0", "llm_provider": settings.llm_provider, "has_api_key": settings.has_llm_key}

    # Static files
    static_dir = FRONTEND_DIR / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    # Frontend pages
    @app.get("/", response_class=HTMLResponse)
    def dashboard(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})

    @app.get("/connectors", response_class=HTMLResponse)
    def connectors_page(request: Request):
        return templates.TemplateResponse("connectors.html", {"request": request})

    @app.get("/mappings", response_class=HTMLResponse)
    def mappings_page(request: Request):
        return templates.TemplateResponse("mappings.html", {"request": request})

    @app.get("/knowledge", response_class=HTMLResponse)
    def knowledge_page(request: Request):
        return templates.TemplateResponse("knowledge.html", {"request": request})

    @app.get("/agents", response_class=HTMLResponse)
    def agents_page(request: Request):
        return templates.TemplateResponse("agents.html", {"request": request})

    @app.get("/quality", response_class=HTMLResponse)
    def quality_page(request: Request):
        return templates.TemplateResponse("quality.html", {"request": request})

    @app.get("/governance", response_class=HTMLResponse)
    def governance_page(request: Request):
        return templates.TemplateResponse("governance.html", {"request": request})

    return app


app = create_app()
