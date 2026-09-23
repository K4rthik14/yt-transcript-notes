"""Note generator service using Gemini LLM."""

from collections.abc import Iterator

from src.llm.client import GeminiClient
from src.services.prompt_loader import load_prompt
from src.utils.constant import (
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    MAX_CHUNK_CHARS,
)
from src.utils.helper import chunk_transcript, ensure_frontmatter


class NoteGenerator:
    """Generate notes from transcripts."""

    def __init__(self) -> None:
        self.client = GeminiClient()

    def _build_prompt(self, transcript: str, note_style: str) -> str:
        template = load_prompt(note_style)
        return template.replace("{{transcript}}", transcript)

    def generate(
        self,
        transcript: str,
        note_style: str,
        model_name: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_output_tokens: int = DEFAULT_MAX_TOKENS,
        source_url: str = "",
        include_frontmatter: bool = True,
    ) -> str:
        """
        Generate Markdown notes from transcript.

        Long transcripts are split into chunks, generated separately,
        then merged with a final synthesis pass.

        Args:
            transcript: Raw transcript text.
            note_style: Selected note style name.
            model_name: Gemini model name.
            temperature: Sampling temperature.
            max_output_tokens: Token output limit.
            source_url: Original YouTube URL for frontmatter.
            include_frontmatter: Prepend Obsidian YAML frontmatter.

        Returns:
            Generated Markdown notes.
        """
        chunks = chunk_transcript(transcript.strip(), MAX_CHUNK_CHARS)

        if len(chunks) == 1:
            markdown = self.client.generate(
                prompt=self._build_prompt(chunks[0], note_style),
                model_name=model_name,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
        else:
            partials = [
                self.client.generate(
                    prompt=self._build_prompt(c, note_style),
                    model_name=model_name,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
                for c in chunks
            ]
            merge_prompt = (
                f"Merge the following {len(partials)} partial {note_style} "
                "note sections into one coherent Markdown document. "
                "Remove duplication, keep the same structure, "
                "return Markdown only.\n\n" + "\n\n---\n\n".join(partials)
            )
            markdown = self.client.generate(
                prompt=merge_prompt,
                model_name=model_name,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )

        if include_frontmatter:
            markdown = ensure_frontmatter(
                markdown,
                source_url=source_url,
                note_style=note_style,
                model=model_name,
            )
        return markdown

    def generate_stream(
        self,
        transcript: str,
        note_style: str,
        model_name: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_output_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> Iterator[str]:
        """Stream Markdown notes for short transcripts (single chunk).

        Chunked transcripts fall back to non-streaming merged generation;
        use :meth:`generate` for those. This yields text deltas.
        """
        chunks = chunk_transcript(transcript.strip(), MAX_CHUNK_CHARS)
        if len(chunks) > 1:
            yield self.generate(
                transcript=transcript,
                note_style=note_style,
                model_name=model_name,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
            return

        yield from self.client.generate_stream(
            prompt=self._build_prompt(chunks[0], note_style),
            model_name=model_name,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )
