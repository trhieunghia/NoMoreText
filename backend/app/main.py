from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.projects import router as projects_router
from app.api.routes.screens import router as screens_router
from app.api.routes.graph import router as graph_router
from app.api.routes.flows import router as flows_router
from app.api.routes.edges import router as edges_router
from app.api.routes.maestro import router as maestro_router
from app.api.routes.runs import router as runs_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router, prefix="/api")
    app.include_router(projects_router, prefix="/api")
    app.include_router(screens_router, prefix="/api")
    app.include_router(graph_router, prefix="/api")
    app.include_router(flows_router, prefix="/api")
    app.include_router(edges_router, prefix="/api")
    app.include_router(maestro_router, prefix="/api")
    app.include_router(runs_router, prefix="/api")
    return app


app = create_app()
