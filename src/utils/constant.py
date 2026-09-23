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
# (custom *.md files in src/prompts/ are auto-discovered at runtime).
NOTE_STYLES: list[str] = [
    "Study Notes",
    "Summary",
    "Cheat Sheet",
    "Atomic Notes",
    "Flashcards",
    "Mindmap",
]

# Rough heuristic: ~4 chars per token for English text.
CHARS_PER_TOKEN: int = 4

# Transcripts longer than this are split into chunks for generation.
MAX_CHUNK_CHARS: int = 30_000

MAX_HISTORY_ITEMS: int = 20
