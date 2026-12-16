"""Application FastAPI : API d'analyse d'image + service du front-end statique."""
import logging

from fastapi import Depends, FastAPI, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from api.config import WEB_DIR, Settings, load_settings
from api.errors import ApiError, FileTooLarge, MissingFile, VlmFailure
from api.schemas import AnalyzeResponse, ErrorResponse, HealthResponse
from api.service import Agent, analyze_image, get_agent

logger = logging.getLogger("api")

ERROR_RESPONSES = {
    code: {"model": ErrorResponse} for code in (400, 413, 415, 500, 502, 504)
}


def get_settings() -> Settings:
    return load_settings()


def get_pipeline() -> Agent:
    try:
        return get_agent()
    except Exception as exc:  # ex. GROQ_API_KEY absente
        logger.exception("Impossible d'initialiser le pipeline")
        raise VlmFailure("Service d'analyse non configuré.") from exc


async def read_limited(file: UploadFile, limit: int) -> bytes:
    """Lit l'upload par blocs et s'arrête dès que la taille maximale est dépassée."""
    chunks: list[bytes] = []
    total = 0
    while chunk := await file.read(1024 * 1024):
        total += len(chunk)
        if total > limit:
            raise FileTooLarge(f"Fichier trop volumineux (maximum {limit // (1024 * 1024)} Mo).")
        chunks.append(chunk)
    return b"".join(chunks)


def create_app() -> FastAPI:
    app = FastAPI(title="Retro Google Lens", docs_url="/api/docs", openapi_url="/api/openapi.json")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=load_settings().cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.exception_handler(ApiError)
    async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_: Request, __: RequestValidationError) -> JSONResponse:
        return JSONResponse({"detail": MissingFile.message}, status_code=MissingFile.status_code)

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse({"detail": str(exc.detail)}, status_code=exc.status_code)

    @app.exception_handler(Exception)
    async def unexpected_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Erreur non gérée", exc_info=exc)
        return JSONResponse({"detail": ApiError.message}, status_code=500)

    @app.get("/api/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        return HealthResponse()

    @app.post("/api/analyze", response_model=AnalyzeResponse, responses=ERROR_RESPONSES)
    async def analyze(
        file: UploadFile,
        settings: Settings = Depends(get_settings),
        agent: Agent = Depends(get_pipeline),
    ) -> AnalyzeResponse:
        data = await read_limited(file, settings.max_upload_bytes)
        if not data:
            raise MissingFile()
        return await analyze_image(data, agent, settings)

    # Monté en dernier : les routes /api ont la priorité.
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
    return app


app = create_app()
