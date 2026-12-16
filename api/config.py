"""Configuration de l'API, lue depuis les variables d'environnement."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"


@dataclass(frozen=True)
class Settings:
    max_upload_bytes: int
    max_image_side: int
    vlm_timeout_s: float
    cors_origins: list[str]


def load_settings() -> Settings:
    origins = os.environ.get("CORS_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000")
    return Settings(
        max_upload_bytes=int(float(os.environ.get("MAX_UPLOAD_MB", "10")) * 1024 * 1024),
        max_image_side=int(os.environ.get("MAX_IMAGE_SIDE", "1600")),
        vlm_timeout_s=float(os.environ.get("VLM_TIMEOUT_S", "30")),
        cors_origins=[o.strip() for o in origins.split(",") if o.strip()],
    )
