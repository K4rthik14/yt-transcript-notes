"""Pydantic request/response models for the YT Transcript Notes API."""

from pydantic import BaseModel

from src.utils.constant import (
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
)

# Supported ranges, mirroring the Streamlit sidebar controls.
TEMPERATURE_MIN: float = 0.0
TEMPERATURE_MAX: float = 1.0
MAX_OUTPUT_TOKENS_MIN: int = 512
MAX_OUTPUT_TOKENS_MAX: int = 8192


class TranscriptRequest(BaseModel):
    """Request body for fetching a transcript from a YouTube URL."""

    url: str


class TranscriptResponse(BaseModel):
    """Response body for a successfully fetched transcript."""

    transcript: str
    word_count: int
    character_count: int


class GenerateNotesRequest(BaseModel):
    """Request body for generating notes from a transcript."""

    transcript: str
    note_style: str
    model_name: str = DEFAULT_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    max_output_tokens: int = DEFAULT_MAX_TOKENS


class GenerateNotesResponse(BaseModel):
    """Response body for generated notes."""

    markdown: str
