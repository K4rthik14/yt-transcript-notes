"""Gemini API client wrapper (google-genai v1+ SDK)."""

import os

from dotenv import load_dotenv

from src.utils.constant import (
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
)

load_dotenv()


def get_api_key() -> str | None:
    """Resolve GEMINI_API_KEY from env, .env, or Streamlit secrets.

    Returns:
        API key string, or None if not configured.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key

    # Optional Streamlit secrets support (for deployed apps).
    # Import here to avoid hard dependency of llm layer on streamlit.
    try:
        import streamlit as st  # type: ignore

        return st.secrets.get("GEMINI_API_KEY")  # type: ignore[no-any-return]
    except Exception:
        return None


def is_configured() -> bool:
    """Check whether a Gemini API key is available."""
    return bool(get_api_key())


class GeminiClient:
    """Wrapper around the Gemini API with configurable parameters.

    The underlying ``google.genai.Client`` is created lazily so that
    importing the app or rendering the UI never crashes when the API
    key is missing. A clear error is raised only when generation is
    actually attempted.
    """

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key or get_api_key()
        self._client = None

    def _ensure_client(self):  # type: ignore[no-untyped-def]
        """Create the SDK client on first use."""
        if self._client is not None:
            return self._client

        if not self._api_key:
            raise RuntimeError(
                "GEMINI_API_KEY not found. Add it to your .env file "
                "or Streamlit secrets, then retry."
            )

        try:
            from google import genai  # type: ignore
        except ImportError as e:
            raise RuntimeError(
                "google-genai package is not installed. "
                "Run: pip install -r requirements.txt"
            ) from e

        self._client = genai.Client(api_key=self._api_key)
        return self._client

    def generate(
        self,
        prompt: str,
        model_name: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_output_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> str:
        """
        Generate text content from Gemini model.

        Args:
            prompt: The full prompt string.
            model_name: Name of the Gemini model.
            temperature: Sampling temperature (0.0 to 1.0).
            max_output_tokens: Maximum tokens in response.

        Returns:
            Generated text content.

        Raises:
            RuntimeError: If Gemini API fails.
        """
        try:
            from google.genai import types  # type: ignore

            client = self._ensure_client()
            config = types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            text = getattr(response, "text", None)
            if not text:
                raise RuntimeError("Gemini returned an empty response.")
            return text
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"Gemini API Error: {e}") from e

    def generate_stream(
        self,
        prompt: str,
        model_name: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_output_tokens: int = DEFAULT_MAX_TOKENS,
    ):  # type: ignore[no-untyped-def]
        """Yield text chunks as the model generates them.

        Yields:
            Incremental text deltas.

        Raises:
            RuntimeError: If Gemini API fails or key is missing.
        """
        try:
            from google.genai import types  # type: ignore

            client = self._ensure_client()
            config = types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
            stream = client.models.generate_content_stream(
                model=model_name,
                contents=prompt,
                config=config,
            )
            for chunk in stream:
                text = getattr(chunk, "text", None)
                if text:
                    yield text
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"Gemini API Error: {e}") from e
