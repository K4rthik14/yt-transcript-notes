"""Steps 1-2: get a transcript, pick a style, generate notes."""

from datetime import datetime

import streamlit as st

from src.llm.client import is_configured
from src.llm.generator import NoteGenerator
from src.services.file_export import save_markdown
from src.services.prompt_loader import list_note_styles
from src.services.transcript_import import parse_transcript_bytes
from src.services.youtube import fetch_transcript_from_url
from src.ui.theme import step_badge
from src.utils.constant import (
    CHARS_PER_TOKEN,
    MAX_CHUNK_CHARS,
    MAX_HISTORY_ITEMS,
    MIN_TRANSCRIPT_LENGTH,
    STYLE_DESCRIPTIONS,
)
from src.utils.helper import (
    calculate_text_stats,
    chunk_transcript,
    ensure_frontmatter,
    estimate_tokens,
    extract_title_from_markdown,
    generate_filename,
)


def _set_transcript(text: str, toast_msg: str) -> None:
    st.session_state.transcript = text
    st.session_state.transcript_text_area = text
    st.toast(toast_msg, icon="✅")
    st.rerun()


def _render_step1() -> str:
    """Render transcript source tabs. Returns current transcript text."""
    step_badge("Step 1 — Add transcript")
    st.subheader("Get your transcript")

    tab_paste, tab_youtube, tab_upload = st.tabs(
        ["✏️ Paste", "▶️ YouTube link", "📁 Upload file"]
    )

    with tab_paste:
        transcript = st.text_area(
            "Paste transcript",
            value=st.session_state.transcript,
            height=260,
            placeholder="Paste the video transcript here…",
            key="transcript_text_area",
            disabled=st.session_state.is_generating,
            label_visibility="collapsed",
        )
        st.session_state.transcript = transcript
        st.caption("Tip: YouTube → ••• → Open transcript → copy the text.")

    with tab_youtube:
        st.write("Fetch captions straight from a YouTube URL.")
        yt_url = st.text_input(
            "YouTube URL",
            value=st.session_state.youtube_url,
            placeholder="https://www.youtube.com/watch?v=…",
            disabled=st.session_state.is_generating,
        )
        st.session_state.youtube_url = yt_url
        if st.button(
            "📥 Fetch transcript",
            use_container_width=True,
            disabled=st.session_state.is_generating or not yt_url.strip(),
        ):
            try:
                with st.spinner("Fetching captions…"):
                    fetched = fetch_transcript_from_url(yt_url)
                _set_transcript(fetched, "Transcript fetched!")
            except Exception as e:
                st.error(f"Couldn't fetch captions: {e}")

    with tab_upload:
        st.write("Upload a transcript file. Timestamps are stripped automatically.")
        uploaded = st.file_uploader(
            "Transcript file",
            type=["txt", "md", "markdown", "srt", "vtt"],
            disabled=st.session_state.is_generating,
            label_visibility="collapsed",
        )
        if uploaded is not None:
            try:
                imported = parse_transcript_bytes(uploaded.name, uploaded.getvalue())
                _set_transcript(imported, f"Loaded {uploaded.name}!")
            except Exception as e:
                st.error(f"Couldn't read that file: {e}")

    return st.session_state.transcript


def _render_transcript_status(transcript: str) -> list[str]:
    """Plain-language status line. Returns chunks for generation."""
    clean = transcript.strip()
    if not clean:
        st.info("Add a transcript above to continue. Any of the three ways works.")
        return []
    if len(clean) < MIN_TRANSCRIPT_LENGTH:
        st.warning(
            f"Almost there — add a little more text "
            f"({len(clean)}/{MIN_TRANSCRIPT_LENGTH} characters)."
        )
        return []

    _, word_count = calculate_text_stats(clean)
    minutes = max(1, round(word_count / 150))
    chunks = chunk_transcript(clean, MAX_CHUNK_CHARS)
    token_est = estimate_tokens(clean, CHARS_PER_TOKEN)

    msg = f"✅ Ready: **{word_count:,} words** (~{minutes} min read)."
    if len(chunks) > 1:
        msg += f" Long video — I'll process it in **{len(chunks)} parts** and merge."
    elif token_est > 20_000:
        msg += " Long video — I'll merge carefully at the end."
    st.success(msg)
    return chunks


def _render_step2() -> None:
    """Style picker with a one-line description for the current choice."""
    step_badge("Step 2 — Pick a style")
    styles = list_note_styles()
    if st.session_state.selected_style not in styles:
        st.session_state.selected_style = styles[0] if styles else ""

    st.session_state.selected_style = st.selectbox(
        "Note style",
        options=styles,
        index=styles.index(st.session_state.selected_style) if styles else 0,
        help="Each style reshapes the same transcript differently.",
    )
    desc = STYLE_DESCRIPTIONS.get(
        st.session_state.selected_style,
        "Custom template from src/prompts/.",
    )
    st.caption(f"→ {desc}")


def _generate_notes(clean_text: str, chunks: list[str]) -> None:
    st.session_state.is_generating = True
    st.session_state.last_saved_path = ""
    st.session_state.show_copy_box = False

    try:
        generator = NoteGenerator()
        style = st.session_state.selected_style
        model = st.session_state.selected_model
        source_url = st.session_state.get("youtube_url", "").strip()
        include_fm = bool(st.session_state.get("include_frontmatter", True))
        use_stream = (
            bool(st.session_state.get("enable_streaming", True)) and len(chunks) <= 1
        )

        if use_stream:
            with st.status("✨ Writing your notes…", expanded=True) as status:
                streamed = st.write_stream(
                    generator.generate_stream(
                        transcript=clean_text,
                        note_style=style,
                        model_name=model,
                        temperature=st.session_state.temperature,
                        max_output_tokens=st.session_state.max_tokens,
                    )
                )
                status.update(label="Tidying up…")
                markdown = streamed or ""
                if include_fm:
                    markdown = ensure_frontmatter(
                        markdown, source_url=source_url, note_style=style, model=model
                    )
                status.update(label="Done!", state="complete")
        else:
            with st.spinner("✨ Writing your notes…"):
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
            st.error("The notes came back empty. Please try again.")
            return

        st.session_state.generated_notes = markdown

        try:
            saved_path = save_markdown(markdown, generate_filename(markdown))
            st.session_state.last_saved_path = str(saved_path)
        except Exception:
            pass

        history = st.session_state.get("history", [])
        history.insert(
            0,
            {
                "title": extract_title_from_markdown(markdown),
                "style": style,
                "model": model,
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "content": markdown,
            },
        )
        st.session_state.history = history[:MAX_HISTORY_ITEMS]
        st.toast("Notes ready!", icon="✅")

    except Exception as e:
        st.error(f"Couldn't generate notes: {e}")
    finally:
        st.session_state.is_generating = False


def render_transcript_input() -> None:
    """Render steps 1-2 plus the single primary action."""
    with st.container():
        transcript = _render_step1()
        chunks = _render_transcript_status(transcript)

        st.divider()
        _render_step2()

        st.write("")
        clean_text = transcript.strip()
        ready = bool(chunks)
        key_ok = is_configured()

        if not key_ok:
            st.warning(
                "🔑 Add your API key first (see Setup in the sidebar), then generate.",
                icon="⚠️",
            )

        generate_clicked = st.button(
            "✨ Generate notes",
            use_container_width=True,
            type="primary",
            disabled=st.session_state.is_generating or not ready or not key_ok,
        )

        if generate_clicked:
            _generate_notes(clean_text, chunks)
            st.rerun()
