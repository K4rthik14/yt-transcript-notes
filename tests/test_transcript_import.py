"""Tests for transcript file import."""

import pytest

from src.services.transcript_import import parse_transcript_bytes


def test_parse_txt():
    out = parse_transcript_bytes("notes.txt", b"hello world")
    assert out == "hello world"


def test_parse_md():
    out = parse_transcript_bytes("notes.md", b"# Title\n\nbody text")
    assert "body text" in out


def test_parse_srt_strips_timestamps():
    srt = (
        b"1\n00:00:01,000 --> 00:00:04,000\nHello world\n\n"
        b"2\n00:00:05,000 --> 00:00:06,000\nSecond line\n"
    )
    out = parse_transcript_bytes("caps.srt", srt)
    assert "Hello world" in out
    assert "Second line" in out
    assert "-->" not in out
    assert "00:00" not in out


def test_parse_vtt_strips_header():
    vtt = b"WEBVTT\n\n00:00.000 --> 00:02.000\nHello <i>world</i>\n"
    out = parse_transcript_bytes("caps.vtt", vtt)
    assert "Hello world" in out
    assert "WEBVTT" not in out


def test_unsupported_extension():
    with pytest.raises(ValueError):
        parse_transcript_bytes("audio.mp3", b"data")


def test_empty_file():
    with pytest.raises(ValueError):
        parse_transcript_bytes("empty.txt", b"   ")
