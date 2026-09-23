"""Sidebar: setup status + advanced options only.

Core flow (transcript, style, generate) lives in the main column so
customers never have to hunt through the sidebar.
"""

import streamlit as st

from src.llm.client import is_configured
from src.utils.constant import (
    CREATIVITY_OPTIONS,
    GEMINI_MODELS,
    LENGTH_OPTIONS,
)


def _label_for_value(options: dict[str, float | int], value: float | int) -> str:
    for label, opt_value in options.items():
        if opt_value == value:
            return label
    return list(options.keys())[0]


def render_sidebar() -> None:
    """Render setup checklist, friendly advanced options, and about."""
    with st.sidebar:
        st.header("Setup")

        if is_configured():
            st.success("API key connected.", icon="✅")
        else:
            st.warning(
                "Add your `GEMINI_API_KEY` to `.env` or Streamlit secrets, "
                "then reload to enable Generate.",
                icon="🔑",
            )

        with st.expander("Advanced options"):
            model_index = (
                GEMINI_MODELS.index(st.session_state.selected_model)
                if st.session_state.selected_model in GEMINI_MODELS
                else 0
            )
            st.session_state.selected_model = st.selectbox(
                "Model",
                options=GEMINI_MODELS,
                index=model_index,
                help="Faster model = quicker notes. Pro = deeper notes.",
            )

            current_creativity = _label_for_value(
                CREATIVITY_OPTIONS, st.session_state.temperature
            )
            creativity_label = st.selectbox(
                "Creativity",
                options=list(CREATIVITY_OPTIONS.keys()),
                index=list(CREATIVITY_OPTIONS.keys()).index(current_creativity),
                help="Precise sticks to the transcript. Creative adds flair.",
            )
            st.session_state.temperature = CREATIVITY_OPTIONS[creativity_label]

            current_length = _label_for_value(
                LENGTH_OPTIONS, st.session_state.max_tokens
            )
            length_label = st.selectbox(
                "Note length",
                options=list(LENGTH_OPTIONS.keys()),
                index=list(LENGTH_OPTIONS.keys()).index(current_length),
                help="Longer notes cover more detail.",
            )
            st.session_state.max_tokens = LENGTH_OPTIONS[length_label]

            st.session_state.include_frontmatter = st.checkbox(
                "Obsidian frontmatter",
                value=bool(st.session_state.get("include_frontmatter", True)),
                help="Adds title, source, date, and tags on top.",
            )
            st.session_state.enable_streaming = st.checkbox(
                "Stream output",
                value=bool(st.session_state.get("enable_streaming", True)),
                help="Show notes as they generate.",
            )

        st.divider()

        if st.button("↺ Start over", use_container_width=True):
            st.session_state.generated_notes = ""
            st.session_state.transcript = ""
            st.session_state.transcript_text_area = ""
            st.session_state.youtube_url = ""
            st.session_state.last_saved_path = ""
            st.session_state.show_copy_box = False
            st.rerun()

        st.divider()
        st.markdown("### About")
        st.write(
            "Paste a transcript, pick a style, get notes you can keep in Obsidian."
        )
        st.caption("Built with Streamlit + Gemini")
