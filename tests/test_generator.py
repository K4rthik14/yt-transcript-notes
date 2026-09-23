"""Tests for NoteGenerator chunking/frontmatter logic (mocked LLM)."""

from unittest.mock import MagicMock

from src.llm.generator import NoteGenerator


def _mocked_generator() -> NoteGenerator:
    gen = NoteGenerator()
    gen.client.generate = MagicMock(side_effect=lambda prompt, **kw: "# Title\n\nbody")
    return gen


def test_generate_single_chunk_frontmatter():
    gen = _mocked_generator()
    out = gen.generate(
        "hello world " * 20,
        "Summary",
        source_url="https://youtu.be/abc",
        include_frontmatter=True,
    )
    assert out.startswith("---")
    assert 'source: "https://youtu.be/abc"' in out
    assert gen.client.generate.call_count == 1


def test_generate_no_frontmatter():
    gen = _mocked_generator()
    out = gen.generate("hello world " * 20, "Summary", include_frontmatter=False)
    assert not out.startswith("---")
    assert out.startswith("# Title")


def test_generate_multi_chunk_merges():
    gen = _mocked_generator()
    long_text = "word " * 20000  # ~100k chars -> multiple chunks
    out = gen.generate(long_text, "Summary", include_frontmatter=True)
    # N partials + 1 merge call
    assert gen.client.generate.call_count > 2
    assert out.startswith("---")


def test_generate_stream_single_chunk():
    gen = NoteGenerator()
    gen.client.generate_stream = MagicMock(return_value=iter(["# A", " B"]))
    chunks = list(gen.generate_stream("hello world " * 20, "Summary"))
    assert "".join(chunks) == "# A B"
