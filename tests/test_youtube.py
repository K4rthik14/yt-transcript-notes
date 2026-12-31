"""Tests for YouTube URL parsing (no network calls)."""

import pytest

from src.services.youtube import extract_video_id


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_extract_video_id_valid(url, expected):
    assert extract_video_id(url) == expected


@pytest.mark.parametrize("url", ["", "   ", "not a url", "https://example.com"])
def test_extract_video_id_invalid(url):
    with pytest.raises(ValueError):
        extract_video_id(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQextra",
        "https://youtube.com.example.com/shorts/dQw4w9WgXcQ",
    ],
)
def test_reject_unrelated_links(url):
    with pytest.raises(ValueError):
        extract_video_id(url)
