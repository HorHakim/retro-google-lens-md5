"""Adaptateur entre l'API HTTP et le pipeline existant (`backend.GoogleLensAgent`)."""
import asyncio
import base64
import io
import logging
import os
import tempfile
from functools import lru_cache
from typing import Protocol

from fastapi.concurrency import run_in_threadpool
from PIL import Image, ImageOps, UnidentifiedImageError

from api.config import Settings
from api.errors import InvalidImage, UnsupportedType, VlmFailure, VlmTimeout
from api.schemas import AnalyzeResponse

logger = logging.getLogger("api.service")

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = 50_000_000  # protection contre les « decompression bombs »


class Agent(Protocol):
    def get_google_research(self, image_path: str) -> tuple[str, float, str]: ...


@lru_cache(maxsize=1)
def get_agent() -> Agent:
    """Instancie le pipeline une seule fois (réutilise le client Groq)."""
    from backend import GoogleLensAgent

    return GoogleLensAgent()


def normalize_image(data: bytes, max_side: int) -> bytes:
    """Valide le contenu réel, corrige l'orientation EXIF, redimensionne et ré-encode en JPEG.

    Le pipeline envoie toujours `data:image/jpeg` : on lui fournit donc un vrai JPEG.
    """
    try:
        with Image.open(io.BytesIO(data)) as img:
            if img.format not in ALLOWED_FORMATS:
                raise UnsupportedType()
            img = ImageOps.exif_transpose(img)
            img.thumbnail((max_side, max_side))
            if img.mode in ("RGBA", "LA", "P"):
                rgba = img.convert("RGBA")
                background = Image.new("RGB", rgba.size, (255, 255, 255))
                background.paste(rgba, mask=rgba.split()[-1])
                img = background
            else:
                img = img.convert("RGB")
            out = io.BytesIO()
            img.save(out, format="JPEG", quality=88)
            return out.getvalue()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError) as exc:
        raise InvalidImage() from exc


def _run_pipeline(agent: Agent, jpeg: bytes) -> tuple[str, float, str]:
    fd, path = tempfile.mkstemp(suffix=".jpg")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(jpeg)
        return agent.get_google_research(path)
    finally:
        os.unlink(path)


async def analyze_image(data: bytes, agent: Agent, settings: Settings) -> AnalyzeResponse:
    jpeg = await run_in_threadpool(normalize_image, data, settings.max_image_side)
    try:
        query, confidence, url = await asyncio.wait_for(
            run_in_threadpool(_run_pipeline, agent, jpeg), timeout=settings.vlm_timeout_s
        )
        confidence = max(0.0, min(1.0, float(confidence)))
        query = str(query)
        url = str(url)
    except asyncio.TimeoutError as exc:
        raise VlmTimeout() from exc
    except Exception as exc:  # erreur Groq, JSON invalide, clé manquante, mauvais type...
        logger.exception("Échec du pipeline VLM")
        raise VlmFailure() from exc

    image = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode("ascii")
    return AnalyzeResponse(query=query, confidence=confidence, google_url=url, image=image)
