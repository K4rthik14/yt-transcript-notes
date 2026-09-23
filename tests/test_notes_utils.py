"""Tests for frontmatter, chunking, and token estimates."""

from src.utils.helper import (
    build_frontmatter,
    chunk_transcript,
    ensure_frontmatter,
    estimate_tokens,
    has_frontmatter,
)


def test_estimate_tokens():
    assert estimate_tokens("") == 0
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("a" * 400) == 100


def test_chunk_short_text_single():
    assert chunk_transcript("hello world", max_chars=100) == ["hello world"]


def test_chunk_long_text_splits():
    text = ("word " * 5000).strip()
    chunks = chunk_transcript(text, max_chars=1000)
    assert len(chunks) > 1
    assert all(len(c) <= 1200 for c in chunks)
    assert " ".join(chunks).split() == text.split()


def test_has_frontmatter():
    assert has_frontmatter("---\ntitle: x\n---\n# Hi")
    assert not has_frontmatter("# Hi\nbody")


def test_build_frontmatter_fields():
    fm = build_frontmatter(
        title='My "Video"',
        source_url="https://youtu.be/abc",
        note_style="Study Notes",
        model="gemini-2.5-flash",
    )
    assert fm.startswith("---")
    assert 'title: "My \\"Video\\""' in fm
    assert "source:" in fm
    assert "tags:" in fm


def test_ensure_frontmatter_adds_once():
    md = "# Title\n\nbody"
    out = ensure_frontmatter(md, source_url="u", note_style="s", model="m")
    assert has_frontmatter(out)
    assert out.endswith("body")
    # Idempotent
    assert ensure_frontmatter(out) == out
