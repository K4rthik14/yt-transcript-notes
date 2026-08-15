"""FastAPI backend for YT Transcript Notes.

Thin API layer in front of the existing Python business logic in ``src``
(the reference Streamlit implementation). Business logic is reused, not
duplicated.

Run locally with:

    uvicorn backend.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
