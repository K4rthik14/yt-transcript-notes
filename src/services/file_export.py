"""File export service for saving generated Markdown notes."""

from pathlib import Path


def save_markdown(
    content: str,
    filename: str,
    output_dir: str | Path = "output",
) -> Path:
    """Save Markdown content to a file in the output directory.

    Args:
        content: Markdown text to write.
        filename: Target filename (e.g. ``my-notes.md``).
        output_dir: Directory to write into. Created if missing.

    Returns:
        Absolute path of the written file.

    Raises:
        ValueError: If content or filename is empty.
    """
    if not content or not content.strip():
        raise ValueError("Cannot save empty Markdown content.")

    if not filename or not filename.strip():
        raise ValueError("Filename must not be empty.")

    # Prevent path traversal: keep only the final path component.
    safe_name = Path(filename.strip()).name
    if not safe_name.endswith(".md"):
        safe_name += ".md"

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    out_path = (out_dir / safe_name).resolve()
    out_path.write_text(content, encoding="utf-8")
    return out_path
