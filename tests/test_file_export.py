"""Tests for file export service."""

import pytest

from src.services.file_export import save_markdown


def test_save_markdown_roundtrip(tmp_path):
    path = save_markdown("# Hi\nhello", "test-notes.md", output_dir=tmp_path)
    assert path.exists()
    assert path.suffix == ".md"
    assert "hello" in path.read_text(encoding="utf-8")


def test_save_markdown_adds_extension(tmp_path):
    path = save_markdown("# Hi", "noext", output_dir=tmp_path)
    assert path.name == "noext.md"


def test_save_markdown_rejects_empty(tmp_path):
    with pytest.raises(ValueError):
        save_markdown("   ", "x.md", output_dir=tmp_path)


def test_save_markdown_blocks_traversal(tmp_path):
    path = save_markdown("# Hi", "../../evil.md", output_dir=tmp_path)
    # Must stay inside output_dir
    assert path.parent == tmp_path.resolve()
    assert path.name == "evil.md"
