"""FastAPI backend for YT Transcript Notes.

Thin API layer in front of the existing Python business logic in ``src``
(the reference Streamlit implementation). Business logic is reused, not
duplicated.

Run locally with:

    uvicorn backend.main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import (
    MAX_OUTPUT_TOKENS_MAX,
    MAX_OUTPUT_TOKENS_MIN,
    TEMPERATURE_MAX,
    TEMPERATURE_MIN,
    GenerateNotesRequest,
    GenerateNotesResponse,
    TranscriptRequest,
    TranscriptResponse,
)
from src.utils.constant import MIN_TRANSCRIPT_LENGTH, NOTE_STYLES
from src.utils.helper import calculate_text_stats

app = FastAPI(
    title="YT Transcript Notes API",
    description="Convert YouTube transcripts into structured Markdown notes.",
    version="0.1.0",
)

# Allow the Next.js dev server to call this API during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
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
        raise HTTPException(status_code=400, detail=str(e)) from e
    except RuntimeError as e:
        # Video unavailable, no/disabled transcript, or a YouTube/network
        # failure. The service already raises user-facing messages.
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Service temporarily unavailable.",
        ) from e

    character_count, word_count = calculate_text_stats(transcript)
    return TranscriptResponse(
        transcript=transcript,
        word_count=word_count,
        character_count=character_count,
    )


@app.post("/api/notes/generate", response_model=GenerateNotesResponse)
def generate_notes(request: GenerateNotesRequest) -> GenerateNotesResponse:
    """Generate structured Markdown notes from a transcript.

    Reuses the existing ``NoteGenerator`` from ``src/llm/generator.py``
    (which itself reuses ``GeminiClient`` and the prompt templates in
    ``src/prompts/``) instead of duplicating the Gemini logic.
    """
    clean_text = request.transcript.strip()

    if not clean_text:
        raise HTTPException(
            status_code=400,
            detail="Please paste a transcript first.",
        )

    if len(clean_text) < MIN_TRANSCRIPT_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Transcript is too short. Minimum requirement is "
                f"{MIN_TRANSCRIPT_LENGTH} characters "
                f"(currently {len(clean_text)} characters)."
            ),
        )

    if request.note_style not in NOTE_STYLES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported note style: {request.note_style}",
        )

    if not TEMPERATURE_MIN <= request.temperature <= TEMPERATURE_MAX:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Temperature must be between {TEMPERATURE_MIN} and {TEMPERATURE_MAX}."
            ),
        )

    if not (
        MAX_OUTPUT_TOKENS_MIN <= request.max_output_tokens <= MAX_OUTPUT_TOKENS_MAX
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                f"max_output_tokens must be between {MAX_OUTPUT_TOKENS_MIN} "
                f"and {MAX_OUTPUT_TOKENS_MAX}."
            ),
        )

    from src.llm.client import is_configured
    from src.utils.constant import GEMINI_MODELS, MAX_CHUNK_CHARS

    if len(clean_text) > MAX_CHUNK_CHARS:
        raise HTTPException(status_code=413, detail="Transcript too long for AI.")
    if request.model_name not in GEMINI_MODELS:
        raise HTTPException(status_code=400, detail="Unsupported model.")
    if not is_configured():
        raise HTTPException(status_code=501, detail="Use browser extraction.")

    try:
        # Imported lazily so the app still boots if the optional
        # google-generativeai dependency is unavailable.
        from src.llm.generator import NoteGenerator

        generator = NoteGenerator()
        markdown = generator.generate(
            transcript=clean_text,
            note_style=request.note_style,
            model_name=request.model_name,
            temperature=request.temperature,
            max_output_tokens=request.max_output_tokens,
        )
    except (ValueError, RuntimeError) as e:
        if getattr(e.__cause__, "code", None) == 429 or "RESOURCE_EXHAUSTED" in str(e):
            raise HTTPException(
                status_code=429, detail="AI limit reached. Try again tomorrow."
            ) from e
        raise HTTPException(
            status_code=503, detail="AI temporarily unavailable."
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Service temporarily unavailable.",
        ) from e

    return GenerateNotesResponse(markdown=markdown)
