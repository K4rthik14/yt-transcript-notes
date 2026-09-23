"""Helper functions for text processing and formatting."""

import re
from datetime import date


def extract_title_from_markdown(markdown_text: str) -> str:
    """
    Extract the main title (# Title) from generated Markdown.

    Args:
        markdown_text: The markdown content string.

    Returns:
        Extracted title or fallback title if not found.
    """
    if not markdown_text:
        return "notes"

    # Search for H1 header, e.g. "# Title Here"
    match = re.search(r"^#\s+(.+)$", markdown_text, re.MULTILINE)
    if match:
        # Strip markdown formatting like bold/italics from title
        clean_title = re.sub(r"[\*\_\`\#]", "", match.group(1)).strip()
        if clean_title:
            return clean_title

    # Fallback to first non-empty line
    for line in markdown_text.splitlines():
        cleaned = line.strip("# ").strip()
        if cleaned:
            return cleaned[:50]

    return "notes"


def generate_filename(markdown_text: str) -> str:
    """
    Generate a clean .md filename based on the markdown title.

    Args:
        markdown_text: The markdown content string.

    Returns:
        Sanitized filename with .md extension.
    """
    title = extract_title_from_markdown(markdown_text)
    # Convert to lowercase and replace spaces/special chars with hyphens
    slug = re.sub(r"[^\w\s-]", "", title.lower()).strip()
    slug = re.sub(r"[-\s]+", "-", slug)

    if not slug:
        slug = "notes"

    return f"{slug}.md"


def calculate_text_stats(text: str) -> tuple[int, int]:
    """
    Calculate character and word count for a given text.

    Args:
        text: Input string.

    Returns:
        Tuple of (character_count, word_count).
    """
    char_count = len(text)
    word_count = len(text.split())
    return char_count, word_count


def estimate_tokens(text: str, chars_per_token: int = 4) -> int:
    """Roughly estimate LLM tokens (~4 chars/token for English)."""
    if not text:
        return 0
    return max(1, len(text) // max(1, chars_per_token))


def chunk_transcript(text: str, max_chars: int = 30_000) -> list[str]:
    """Split a long transcript into chunks on paragraph boundaries.

    Args:
        text: Full transcript text.
        max_chars: Maximum characters per chunk.

    Returns:
        List of chunk strings (single chunk if under limit).
    """
    clean = text.strip()
    if len(clean) <= max_chars:
        return [clean]

    # Split on blank lines first, fall back to sentences, then hard split.
    paragraphs = re.split(r"\n\s*\n", clean)
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        if current_len + len(para) + 2 <= max_chars:
            current.append(para)
            current_len += len(para) + 2
            continue
        if current:
            chunks.append("\n\n".join(current))
            current, current_len = [], 0
        # Oversized single paragraph: split by sentences, then hard.
        if len(para) > max_chars:
            sentences = re.split(r"(?<=[.!?])\s+", para)
            buf, buf_len = [], 0
            for sent in sentences:
                if buf_len + len(sent) + 1 <= max_chars:
                    buf.append(sent)
                    buf_len += len(sent) + 1
                else:
                    if buf:
                        chunks.append(" ".join(buf))
                    buf, buf_len = [sent], len(sent)
                    # Extremely long sentence: hard cut.
                    while len(buf[0]) > max_chars:
                        chunks.append(buf[0][:max_chars])
                        buf[0] = buf[0][max_chars:]
                        buf_len = len(buf[0])
            if buf:
                chunks.append(" ".join(buf))
        else:
            current = [para]
            current_len = len(para)

    if current:
        chunks.append("\n\n".join(current))

    return [c for c in chunks if c.strip()]


def has_frontmatter(markdown_text: str) -> bool:
    """Check whether Markdown already starts with YAML frontmatter."""
    return markdown_text.lstrip().startswith("---")


def _sanitize_yaml_value(value: str) -> str:
    """Escape double quotes for safe double-quoted YAML scalars."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def build_frontmatter(
    title: str,
    source_url: str = "",
    note_style: str = "",
    model: str = "",
    tags: list[str] | None = None,
    created: str | None = None,
) -> str:
    """Build an Obsidian-compatible YAML frontmatter block."""
    safe_title = _sanitize_yaml_value(title or "notes")
    safe_source = _sanitize_yaml_value(source_url)
    safe_style = _sanitize_yaml_value(note_style)
    safe_model = _sanitize_yaml_value(model)
    created_str = created or date.today().isoformat()
    tags = tags or ["youtube", "notes"]

    tags_lines = "\n".join(f"  - {t}" for t in tags)
    return (
        "---\n"
        f'title: "{safe_title}"\n'
        f'source: "{safe_source}"\n'
        f'style: "{safe_style}"\n'
        f'model: "{safe_model}"\n'
        f"created: {created_str}\n"
        "tags:\n"
        f"{tags_lines}\n"
        "---"
    )


def ensure_frontmatter(
    markdown_text: str,
    source_url: str = "",
    note_style: str = "",
    model: str = "",
) -> str:
    """Prepend frontmatter unless the Markdown already has it."""
    if has_frontmatter(markdown_text):
        return markdown_text
    title = extract_title_from_markdown(markdown_text)
    frontmatter = build_frontmatter(
        title=title,
        source_url=source_url,
        note_style=note_style,
        model=model,
    )
    return f"{frontmatter}\n\n{markdown_text.lstrip()}"
