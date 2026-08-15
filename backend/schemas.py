"""Pydantic request/response models for the YT Transcript Notes API."""

from pydantic import BaseModel


class TranscriptRequest(BaseModel):
    """Request body for fetching a transcript from a YouTube URL."""

    url: str


class TranscriptResponse(BaseModel):
    """Response body for a successfully fetched transcript."""

    transcript: str
    word_count: int
    character_count: int
