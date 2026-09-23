"""Transcript file import service (.txt/.md/.srt/.vtt)."""

import re

ALLOWED_EXTENSIONS = (".txt", ".md", ".markdown", ".srt", ".vtt")


def _strip_srt_vtt(text: str) -> str:
    """Remove timestamps, cue numbers, and headers from SRT/VTT content."""
    lines = text.splitlines()
    kept: list[str] = []

    for line in lines:
        s = line.strip()
        if not s:
            continue
        # Skip WEBVTT header, NOTE comments, cue numbers.
        if s.upper() == "WEBVTT" or s.startswith("NOTE"):
            continue
        if re.fullmatch(r"\d+", s):
            continue
        # Skip timestamp lines: 00:00:01,000 --> 00:00:04,000
        if "-->" in s:
            continue
        # Strip inline tags like <i>, <c.color>, &nbsp;
        s = re.sub(r"<[^>]+>", "", s)
        s = s.replace("&nbsp;", " ").strip()
        if s:
            kept.append(s)

    # De-duplicate consecutive repeated lines (common in auto captions).
    deduped: list[str] = []
    for line in kept:
        if not deduped or deduped[-1] != line:
            deduped.append(line)

    return " ".join(deduped).strip()


def parse_transcript_bytes(filename: str, raw: bytes) -> str:
    """Decode an uploaded file and return clean transcript text.

    Args:
        filename: Original upload filename (used for extension).
        raw: File bytes.

    Returns:
        Clean transcript string.

    Raises:
        ValueError: On unsupported extension or undecodable content.
    """
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("utf-8", errors="replace")

    text = text.strip()
    if not text:
        raise ValueError("Uploaded file is empty.")

    if ext in (".srt", ".vtt"):
        text = _strip_srt_vtt(text)

    # Collapse excessive whitespace.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    if not text:
        raise ValueError("No usable transcript text found in file.")

    return text
