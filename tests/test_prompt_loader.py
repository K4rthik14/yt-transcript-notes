"""Tests for prompt loading and style registry."""

import pytest

from src.services.prompt_loader import list_note_styles, load_prompt
from src.utils.constant import NOTE_STYLES


def test_note_styles_in_sync():
    assert set(list_note_styles()) == set(NOTE_STYLES)


def test_load_study_prompt_contains_placeholder():
    prompt = load_prompt("Study Notes")
    assert "{{transcript}}" in prompt
    assert len(prompt) > 100


def test_load_summary_prompt():
    assert "{{transcript}}" in load_prompt("Summary")


def test_load_new_styles():
    for style in ["Cheat Sheet", "Atomic Notes", "Flashcards"]:
        prompt = load_prompt(style)
        assert "{{transcript}}" in prompt
        assert "Markdown" in prompt


def test_load_unsupported_style():
    with pytest.raises(ValueError):
        load_prompt("Nonexistent Style")
