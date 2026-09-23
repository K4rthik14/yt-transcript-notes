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

# Plain-language descriptions shown next to each note style.
STYLE_DESCRIPTIONS: dict[str, str] = {
    "Study Notes": "Structured revision notes: summary, concepts, takeaways.",
    "Summary": "Short high-level overview in a few minutes.",
    "Cheat Sheet": "Quick-reference tables, commands, and gotchas.",
    "Atomic Notes": "Small linked notes for your Obsidian vault.",
    "Flashcards": "Q&A cards and a quiz for active recall.",
    "Mindmap": "Visual Mermaid mindmap plus branch notes.",
}

# Friendly labels -> raw values (keeps sidebar jargon-free).
CREATIVITY_OPTIONS: dict[str, float] = {
    "Precise": 0.3,
    "Balanced": 0.7,
    "Creative": 1.0,
}

LENGTH_OPTIONS: dict[str, int] = {
    "Concise": 2048,
    "Detailed": 4096,
    "Comprehensive": 8192,
}
