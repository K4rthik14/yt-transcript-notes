"""Tests for src/utils/helper.py."""

from src.utils.helper import (
    calculate_text_stats,
    extract_title_from_markdown,
    generate_filename,
)


def test_extract_title_from_h1():
    assert extract_title_from_markdown("# Hello World\nbody") == "Hello World"


def test_extract_title_strips_formatting():
    assert extract_title_from_markdown("# **Bold Title**") == "Bold Title"


def test_extract_title_fallback():
    assert extract_title_from_markdown("") == "notes"
    assert extract_title_from_markdown("Just a line") == "Just a line"


def test_generate_filename_slug():
    assert generate_filename("# Hello World!") == "hello-world.md"


def test_generate_filename_fallback():
    assert generate_filename("") == "notes.md"


def test_calculate_text_stats():
    chars, words = calculate_text_stats("hello world")
    assert chars == 11
    assert words == 2
