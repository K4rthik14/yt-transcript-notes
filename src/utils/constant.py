"""Application constants and default configuration values."""

import os

GEMINI_MODELS: list[str] = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
]

DEFAULT_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
if DEFAULT_MODEL not in GEMINI_MODELS:
    DEFAULT_MODEL = GEMINI_MODELS[0]

DEFAULT_TEMPERATURE: float = 0.7
DEFAULT_MAX_TOKENS: int = 4096

MIN_TRANSCRIPT_LENGTH: int = 50

# Must stay in sync with PROMPT_FILES in src/services/prompt_loader.py
NOTE_STYLES: list[str] = [
    "Study Notes",
    "Summary",
]
