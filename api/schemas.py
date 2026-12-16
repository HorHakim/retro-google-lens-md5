from pydantic import BaseModel, Field


class AnalyzeResponse(BaseModel):
    query: str = Field(description="Requête de recherche générée par le VLM (vide si rien d'identifiable)")
    confidence: float = Field(ge=0, le=1, description="Confiance du VLM entre 0 et 1")
    google_url: str = Field(description="URL de recherche Google correspondante")
    image: str = Field(description="Image analysée, en data URI base64")


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str = "ok"
