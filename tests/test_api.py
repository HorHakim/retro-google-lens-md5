import io
import time

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from api.main import app, get_pipeline, get_settings
from api.config import Settings


class FakeAgent:
    def __init__(self, result=("sac longchamp noir", 0.82, "https://www.google.com/search?q=sac"), exc=None, delay=0.0):
        self.result, self.exc, self.delay = result, exc, delay
        self.paths: list[str] = []

    def get_google_research(self, image_path):
        self.paths.append(image_path)
        time.sleep(self.delay)
        if self.exc:
            raise self.exc
        return self.result


def make_image(fmt="PNG", size=(64, 48)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, "red").save(buf, format=fmt)
    return buf.getvalue()


def settings(**kw) -> Settings:
    base = dict(max_upload_bytes=1024 * 1024, max_image_side=1600, vlm_timeout_s=5, cors_origins=[])
    return Settings(**{**base, **kw})


@pytest.fixture
def agent():
    return FakeAgent()


@pytest.fixture
def client(agent):
    app.dependency_overrides[get_pipeline] = lambda: agent
    app.dependency_overrides[get_settings] = lambda: settings()
    yield TestClient(app)
    app.dependency_overrides.clear()


def post(client, data: bytes, name="a.png", ctype="image/png"):
    return client.post("/api/analyze", files={"file": (name, data, ctype)})


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "WEBP"])
def test_analyze_success(client, agent, fmt):
    r = post(client, make_image(fmt))
    assert r.status_code == 200
    body = r.json()
    assert body["query"] == "sac longchamp noir"
    assert body["confidence"] == 0.82
    assert body["google_url"].startswith("https://www.google.com/search?q=")
    assert body["image"].startswith("data:image/jpeg;base64,")
    assert agent.paths and agent.paths[0].endswith(".jpg")


def test_empty_query_is_ok(client, agent):
    agent.result = ("", 0, "https://www.google.com/search?q=")
    r = post(client, make_image())
    assert r.status_code == 200 and r.json()["query"] == ""


def test_unsupported_type(client):
    r = post(client, make_image("GIF"), "a.gif", "image/gif")
    assert r.status_code == 415 and "detail" in r.json()


def test_not_an_image(client):
    r = post(client, b"hello world", "a.png", "image/png")
    assert r.status_code == 400 and "detail" in r.json()


def test_missing_file(client):
    r = client.post("/api/analyze")
    assert r.status_code == 400 and "detail" in r.json()


def test_too_large(client):
    app.dependency_overrides[get_settings] = lambda: settings(max_upload_bytes=100)
    r = post(client, make_image(size=(300, 300)))
    assert r.status_code == 413 and "detail" in r.json()


def test_vlm_error(client, agent):
    agent.exc = RuntimeError("boom secret")
    r = post(client, make_image())
    assert r.status_code == 502
    assert "secret" not in r.json()["detail"]


def test_vlm_invalid_json_keys(client, agent):
    agent.exc = KeyError("requete_recherche")
    assert post(client, make_image()).status_code == 502


def test_vlm_timeout(client, agent):
    agent.delay = 0.5
    app.dependency_overrides[get_settings] = lambda: settings(vlm_timeout_s=0.05)
    assert post(client, make_image()).status_code == 504


def test_static_index(client):
    r = client.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
