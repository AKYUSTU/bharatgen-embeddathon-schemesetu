from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from schemesetu.config import PROJECT_ROOT, Settings
from schemesetu.corpus import load_passages
from schemesetu.embeddings import Param2Client, Param2Error
from schemesetu.models import SearchRequest, SearchResponse
from schemesetu.retrieval import SearchService

TEMPLATES = Jinja2Templates(directory=str(PROJECT_ROOT / "templates"))


def create_app(
    settings: Settings | None = None,
    embedding_client: Param2Client | None = None,
) -> FastAPI:
    app_settings = settings or Settings()
    passages = load_passages()
    client = embedding_client or Param2Client(app_settings)
    service = SearchService(app_settings, passages, client)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await client.close()

    app = FastAPI(
        title="SchemeSetu",
        description=(
            "Find official farmer-scheme information by meaning in Hindi or English. "
            "Search uses Param 2 Embedding only."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    app.state.search_service = service
    app.mount(
        "/static",
        StaticFiles(directory=str(PROJECT_ROOT / "static")),
        name="static",
    )

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def home(request: Request) -> HTMLResponse:
        return TEMPLATES.TemplateResponse(
            request=request,
            name="index.html",
            context={},
        )

    @app.get("/health")
    async def health() -> dict[str, int | str | bool]:
        return {
            "status": "ok",
            "passages": len(passages),
            "param2_configured": app_settings.has_param2_credentials,
        }

    @app.post("/api/search", response_model=SearchResponse)
    async def search(search_request: SearchRequest) -> SearchResponse:
        query = search_request.query.strip()
        if not query:
            raise HTTPException(status_code=422, detail="Enter a search question.")
        if len(query) > app_settings.max_query_characters:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Your question is too long. Keep it under "
                    f"{app_settings.max_query_characters} characters."
                ),
            )
        try:
            results = await service.search(
                query,
                search_request.top_k or app_settings.default_top_k,
            )
        except Param2Error as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

        return SearchResponse(
            query=query,
            results=results,
            no_reliable_match=not results,
            threshold=app_settings.min_similarity_threshold,
        )

    return app


app = create_app()
