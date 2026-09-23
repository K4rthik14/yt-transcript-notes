"""Sidebar UI component for app settings and information."""

import streamlit as st

from src.llm.client import is_configured
from src.services.prompt_loader import list_note_styles
from src.utils.constant import GEMINI_MODELS


def render_sidebar() -> None:
    """Render application settings and controls in the sidebar."""
    with st.sidebar:
        st.header("⚙️ Settings")

        if not is_configured():
            st.warning(
                "GEMINI_API_KEY not set. Add it to `.env` or "
                "Streamlit secrets to enable generation.",
                icon="🔑",
            )

        st.subheader("Model Configuration")

        model_index = (
            GEMINI_MODELS.index(st.session_state.selected_model)
            if st.session_state.selected_model in GEMINI_MODELS
            else 0
        )

        st.session_state.selected_model = st.selectbox(
            "Gemini Model",
            options=GEMINI_MODELS,
            index=model_index,
            help="Select the Gemini model to use for notes generation.",
        )

        st.session_state.temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=float(st.session_state.temperature),
            step=0.05,
            help="Higher values are more creative, lower more deterministic.",
        )

        st.session_state.max_tokens = st.slider(
            "Max Output Tokens",
            min_value=512,
            max_value=8192,
            value=int(st.session_state.max_tokens),
            step=256,
            help="Maximum length of generated notes in tokens.",
        )

        st.divider()

        st.subheader("Output Configuration")

        styles = list_note_styles()
        if st.session_state.selected_style not in styles:
            st.session_state.selected_style = styles[0] if styles else ""
        style_index = styles.index(st.session_state.selected_style) if styles else 0

        st.session_state.selected_style = st.selectbox(
            "Note Style",
            options=styles,
            index=style_index,
            help="Choose how the transcript should be transformed. "
            "Drop a custom *.md template with {{transcript}} into "
            "src/prompts/ to add your own style.",
        )

        st.session_state.include_frontmatter = st.checkbox(
            "Obsidian frontmatter",
            value=bool(st.session_state.get("include_frontmatter", True)),
            help="Prepend YAML title/source/style/model/date/tags.",
        )

        st.session_state.enable_streaming = st.checkbox(
            "Stream output",
            value=bool(st.session_state.get("enable_streaming", True)),
            help="Render tokens live for short transcripts.",
        )

        st.divider()

        st.markdown("### About")
        st.write(
            "Convert YouTube transcripts into structured, "
            "Obsidian-ready Markdown notes using AI."
        )

        st.divider()
        st.caption("🚀 Built with Streamlit + Gemini")
