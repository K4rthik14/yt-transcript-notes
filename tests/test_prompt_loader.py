"""Tests for prompt loading and style registry."""

import pytest

from src.services.prompt_loader import list_note_styles, load_prompt
from src.utils.constant import NOTE_STYLES


def test_note_styles_in_sync():
    # Core styles must always be discoverable; custom *.md files may add more.
    assert set(NOTE_STYLES) <= set(list_note_styles())


def test_load_study_prompt_contains_placeholder():
    prompt = load_prompt("Study Notes")
    assert "{{transcript}}" in prompt
    assert len(prompt) > 100


def test_load_summary_prompt():
    assert "{{transcript}}" in load_prompt("Summary")


def test_load_new_styles():
    for style in ["Cheat Sheet", "Atomic Notes", "Flashcards", "Mindmap"]:
        prompt = load_prompt(style)
        assert "{{transcript}}" in prompt
        assert "Markdown" in prompt


def test_discover_custom_template(tmp_path, monkeypatch):
    from src.services import prompt_loader as pl

    custom = tmp_path / "my_custom.md"
    custom.write_text("Hello {{transcript}}", encoding="utf-8")
    monkeypatch.setattr(pl, "PROMPTS_DIR", tmp_path)
    pl.load_prompt.cache_clear()
    try:
        assert "My Custom" in pl.list_note_styles()
        assert "{{transcript}}" in pl.load_prompt("My Custom")
    finally:
        pl.load_prompt.cache_clear()


def test_load_unsupported_style():
    with pytest.raises(ValueError):
        load_prompt("Nonexistent Style")
