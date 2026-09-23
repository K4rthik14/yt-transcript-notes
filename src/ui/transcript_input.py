"""Transcript input section UI component."""

from datetime import datetime

import streamlit as st

from src.llm.generator import NoteGenerator
from src.services.file_export import save_markdown
from src.services.transcript_import import parse_transcript_bytes
from src.services.youtube import fetch_transcript_from_url
from src.utils.constant import (
    CHARS_PER_TOKEN,
    MAX_CHUNK_CHARS,
    MAX_HISTORY_ITEMS,
    MIN_TRANSCRIPT_LENGTH,
)
from src.utils.helper import (
    calculate_text_stats,
    chunk_transcript,
    ensure_frontmatter,
    estimate_tokens,
    extract_title_from_markdown,
    generate_filename,
)


def _clear_transcript() -> None:
    """Clear both the transcript value and its text-area widget state."""
    st.session_state.transcript = ""
    st.session_state.transcript_text_area = ""


def render_transcript_input() -> None:
    """Render YouTube URL fetch input, transcript text area, text stats, and actions."""
    with st.container():
        st.subheader("📄 Transcript")

        # YouTube URL Input Section
        yt_col_input, yt_col_btn = st.columns([3, 1])

        with yt_col_input:
            yt_url = st.text_input(
                label="YouTube URL (Optional)",
                value=st.session_state.youtube_url,
                placeholder="https://www.youtube.com/watch?v=...",
                disabled=st.session_state.is_generating,
            )
            st.session_state.youtube_url = yt_url

        with yt_col_btn:
            st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
            fetch_clicked = st.button(
                "📥 Fetch Transcript",
                use_container_width=True,
                disabled=st.session_state.is_generating,
            )

        if fetch_clicked:
            if not yt_url.strip():
                st.warning("Please enter a YouTube URL first.")
            else:
                try:
                    with st.spinner("Fetching YouTube transcript..."):
                        fetched_text = fetch_transcript_from_url(yt_url)
                    st.session_state.transcript = fetched_text
                    st.session_state.transcript_text_area = fetched_text
                    st.toast("Transcript fetched successfully!", icon="✅")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to fetch transcript: {e}")

        # Transcript Text Area
        uploaded = st.file_uploader(
            "Upload transcript file (.txt / .md / .srt / .vtt)",
            type=["txt", "md", "markdown", "srt", "vtt"],
            disabled=st.session_state.is_generating,
        )
        if uploaded is not None:
            try:
                imported_text = parse_transcript_bytes(
                    uploaded.name, uploaded.getvalue()
                )
                st.session_state.transcript = imported_text
                st.session_state.transcript_text_area = imported_text
                st.toast(f"Loaded {uploaded.name} successfully!", icon="✅")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to import file: {e}")

        transcript = st.text_area(
            label="Paste your YouTube transcript",
            value=st.session_state.transcript,
            height=350,
            placeholder="Paste the transcript here...",
            key="transcript_text_area",
            disabled=st.session_state.is_generating,
        )

        st.session_state.transcript = transcript

        char_count, word_count = calculate_text_stats(transcript)
        token_est = estimate_tokens(transcript, CHARS_PER_TOKEN)
        chunks = (
            chunk_transcript(transcript, MAX_CHUNK_CHARS) if transcript.strip() else []
        )

        col_action, col_clear, col_stats = st.columns([2, 2, 3])

        with col_action:
            generate_disabled = st.session_state.is_generating
            generate_clicked = st.button(
                "✨ Generate Notes",
                use_container_width=True,
                disabled=generate_disabled,
                type="primary",
            )

        with col_clear:
            st.button(
                "🗑️ Clear Transcript",
                use_container_width=True,
                disabled=st.session_state.is_generating or not transcript,
                on_click=_clear_transcript,
            )

        with col_stats:
            st.caption(
                f"📊 **Characters:** {char_count:,} | **Words:** {word_count:,} "
                f"| **~Tokens:** {token_est:,}"
            )

        if len(chunks) > 1:
            st.info(
                f"Long transcript detected: {len(chunks)} chunks. "
                "Notes will be generated per chunk, then merged.",
                icon="📚",
            )
        if generate_clicked:
            clean_text = transcript.strip()

            if not clean_text:
                st.warning("Please paste a transcript first.")
                return

            if len(clean_text) < MIN_TRANSCRIPT_LENGTH:
                st.warning(
                    f"Transcript too short: {len(clean_text)} chars, "
                    f"minimum is {MIN_TRANSCRIPT_LENGTH}."
                )
                return

            st.session_state.is_generating = True
            st.session_state.last_saved_path = ""

            try:
                generator = NoteGenerator()
                style = st.session_state.selected_style
                model = st.session_state.selected_model
                source_url = st.session_state.get("youtube_url", "").strip()
                include_fm = bool(st.session_state.get("include_frontmatter", True))
                use_stream = (
                    bool(st.session_state.get("enable_streaming", True))
                    and len(chunks) <= 1
                )

                if use_stream:
                    with st.status("✨ Generating notes...", expanded=True) as status:
                        streamed = st.write_stream(
                            generator.generate_stream(
                                transcript=clean_text,
                                note_style=style,
                                model_name=model,
                                temperature=st.session_state.temperature,
                                max_output_tokens=st.session_state.max_tokens,
                            )
                        )
                        status.update(label="Applying finishing touches...")
                        markdown = streamed or ""
                        if include_fm:
                            markdown = ensure_frontmatter(
                                markdown,
                                source_url=source_url,
                                note_style=style,
                                model=model,
                            )
                        status.update(label="Done!", state="complete")
                else:
                    with st.spinner("✨ Transforming transcript into notes..."):
                        markdown = generator.generate(
                            transcript=clean_text,
                            note_style=style,
                            model_name=model,
                            temperature=st.session_state.temperature,
                            max_output_tokens=st.session_state.max_tokens,
                            source_url=source_url,
                            include_frontmatter=include_fm,
                        )

                if not markdown.strip():
                    st.error("Generation returned empty notes. Try again.")
                    return

                st.session_state.generated_notes = markdown

                # Persist to output/ and record history.
                try:
                    filename = generate_filename(markdown)
                    saved_path = save_markdown(markdown, filename)
                    st.session_state.last_saved_path = str(saved_path)
                except Exception:
                    pass

                entry = {
                    "title": extract_title_from_markdown(markdown),
                    "style": style,
                    "model": model,
                    "created_at": datetime.now().isoformat(timespec="seconds"),
                    "content": markdown,
                }
                history = st.session_state.get("history", [])
                history.insert(0, entry)
                st.session_state.history = history[:MAX_HISTORY_ITEMS]

                st.toast("Notes generated successfully!", icon="✅")

            except Exception as e:
                st.error(f"Failed to generate notes: {e}")

            finally:
                st.session_state.is_generating = False
