# src/services/prompt_loader.py

from functools import lru_cache
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

# Explicit display names for core styles. Any other *.md file dropped
# into src/prompts/ is auto-registered as Title Case ("my_style.md"
# -> "My Style"), enabling custom templates without code changes.
PROMPT_FILES = {
    "Study Notes": "study.md",
    "Summary": "summary.md",
    "Cheat Sheet": "cheat_sheet.md",
    "Atomic Notes": "atomic.md",
    "Flashcards": "flashcards.md",
    "Mindmap": "mindmap.md",
}


def _pretty_name(stem: str) -> str:
    return stem.replace("-", " ").replace("_", " ").title()


def discover_prompts() -> dict[str, str]:
    """Scan prompts dir, merging explicit registry with custom *.md files."""
    discovered: dict[str, str] = dict(PROMPT_FILES)
    if not PROMPTS_DIR.is_dir():
        return discovered
    known_files = set(discovered.values())
    for path in sorted(PROMPTS_DIR.glob("*.md")):
        if path.name in known_files:
            continue
        name = _pretty_name(path.stem)
        # Avoid collisions with explicit names.
        if name not in discovered:
            discovered[name] = path.name
    return discovered


def list_note_styles() -> list[str]:
    """Return the supported note styles (core + custom discovered)."""
    return list(discover_prompts().keys())


def _resolve_filename(note_style: str) -> str | None:
    return discover_prompts().get(note_style)


@lru_cache(maxsize=32)
def load_prompt(note_style: str) -> str:
    """
    Load the prompt template for the selected note style.

    Args:
        note_style: Selected note style.

    Returns:
        Prompt template as a string.

    Raises:
        FileNotFoundError: If the prompt file doesn't exist.
        ValueError: If the note style is unsupported.
    """
    filename = _resolve_filename(note_style)

    if filename is None:
        raise ValueError(f"Unsupported note style: {note_style}")

    prompt_path = PROMPTS_DIR / filename

    if not prompt_path.exists():
        load_prompt.cache_clear()
        raise FileNotFoundError(f"Prompt not found: {prompt_path}")

    return prompt_path.read_text(encoding="utf-8")
