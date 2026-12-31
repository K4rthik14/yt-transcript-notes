from fastapi.testclient import TestClient

from backend.main import app
from src.llm import client, generator

api = TestClient(app)
body = {"transcript": "Some words for a caption. " * 4, "note_style": "Study Notes"}


def test_keyless_mode(monkeypatch):
    monkeypatch.setattr(client, "is_configured", lambda: False)
    assert api.post("/api/notes/generate", json=body).status_code == 501


def test_quota_does_not_expose_provider_errors(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("RESOURCE_EXHAUSTED sensitive provider text")

    monkeypatch.setattr(client, "is_configured", lambda: True)
    monkeypatch.setattr(generator.NoteGenerator, "generate", fail)
    response = api.post("/api/notes/generate", json=body)
    assert response.status_code == 429
    assert "sensitive" not in response.text
