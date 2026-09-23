"""Tests for Gemini client config handling (no network calls)."""

from src.llm.client import GeminiClient


def test_client_does_not_crash_without_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    # Must not raise at construction time (lazy init)
    client = GeminiClient(api_key=None)
    assert client is not None


def test_generate_without_key_raises_helpful_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = GeminiClient(api_key="")
    try:
        client.generate("hello")
    except RuntimeError as e:
        assert "GEMINI_API_KEY" in str(e)
    else:
        raise AssertionError("Expected RuntimeError for missing API key")
