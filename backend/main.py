"""FastAPI backend for YT Transcript Notes.

Thin API layer in front of the existing Python business logic in ``src``
(the reference Streamlit implementation). Business logic is reused, not
duplicated.

Run locally with:

    uvicorn backend.main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import TranscriptRequest, TranscriptResponse

from src.utils.helper import calculate_text_stats

app = FastAPI(
    title="YT Transcript Notes API",
    description="Convert YouTube transcripts into structured Markdown notes.",
    version="0.1.0",
)

# Allow the Next.js dev server to call this API during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/api/transcript/youtube", response_model=TranscriptResponse)
def fetch_youtube_transcript(
    request: TranscriptRequest,
) -> TranscriptResponse:
    """Fetch a plain-text transcript for a YouTube URL.

    Reuses the existing ``fetch_transcript_from_url`` implementation from
    ``src/services/youtube.py`` (the reference Streamlit implementation)
    instead of duplicating its logic.
    """
    try:
        # Imported lazily so the app still boots if the optional
        # youtube-transcript-api dependency is unavailable.
        from src.services.youtube import fetch_transcript_from_url

        transcript = fetch_transcript_from_url(request.url)
    except ValueError as e:
        # Invalid or unparseable YouTube URL.
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        # Video unavailable, no/disabled transcript, or a YouTube/network
        # failure. The service already raises user-facing messages.
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {e}",
        )

    character_count, word_count = calculate_text_stats(transcript)
    return TranscriptResponse(
        transcript=transcript,
        word_count=word_count,
        character_count=character_count,
    )
