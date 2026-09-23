"""Streamlit application main entry point."""

import streamlit as st

# UI Components
from src.ui.output import render_output
from src.ui.sidebar import render_sidebar
from src.ui.theme import inject_theme
from src.ui.transcript_input import render_transcript_input
from src.utils.constant import (
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
)


def initialize_session_state() -> None:
    """Initialize default Streamlit session state variables."""
    defaults = {
        "generated_notes": "",
        "selected_style": "Study Notes",
        "selected_model": DEFAULT_MODEL,
        "temperature": DEFAULT_TEMPERATURE,
        "max_tokens": DEFAULT_MAX_TOKENS,
        "youtube_url": "",
        "transcript": "",
        "is_generating": False,
        "view_mode": "Preview",
        "include_frontmatter": True,
        "enable_streaming": True,
        "history": [],
        "last_saved_path": "",
        "show_copy_box": False,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _render_progress() -> None:
    """Show a simple 3-step indicator based on current state."""
    has_transcript = bool(st.session_state.get("transcript", "").strip())
    has_notes = bool(st.session_state.get("generated_notes", "").strip())

    step1 = "✅" if has_transcript else "1️⃣"
    step2 = "✅" if has_notes else ("2️⃣" if has_transcript else "▫️")
    step3 = "✅" if has_notes else "▫️"

    c1, c2, c3 = st.columns(3)
    c1.caption(f"{step1} **Step 1** — Add transcript")
    c2.caption(f"{step2} **Step 2** — Pick style & generate")
    c3.caption(f"{step3} **Step 3** — Read & save")


def main() -> None:
    """Application entry point."""
    st.set_page_config(
        page_title="YT Transcript Notes",
        page_icon="📝",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()
    inject_theme()

    st.title("📝 YT Transcript Notes")
    st.markdown(
        "<p class='hero-sub'>Turn any YouTube video into clean, "
        "Obsidian-ready notes. Three steps, under a minute.</p>",
        unsafe_allow_html=True,
    )

    _render_progress()
    st.divider()

    # Sidebar: setup + advanced only. Core flow stays in main column.
    render_sidebar()

    # Step 1 + 2: input, style, generate.
    render_transcript_input()

    st.divider()

    # Step 3: reading + actions.
    render_output()

    st.divider()
    st.caption(
        "Your transcript never leaves your session except for the AI request. "
        "Notes save to `output/` and stay in History until you clear them."
    )


if __name__ == "__main__":
    main()
