"""Step 3: read the notes, download / copy / revisit history."""

import streamlit as st

from src.ui.download import render_download_button
from src.ui.theme import step_badge
from src.utils.helper import generate_filename


def _restore_from_history(index: int) -> None:
    history = st.session_state.get("history", [])
    if 0 <= index < len(history):
        st.session_state.generated_notes = history[index]["content"]
        st.session_state.show_copy_box = False


def render_output() -> None:
    """Render step 3 with a clear empty state and one action row."""
    step_badge("Step 3 — Read & save")
    st.subheader("Your notes")

    if not st.session_state.generated_notes:
        st.info("Your notes will appear here once you click **Generate notes**.")
        _render_history()
        return

    saved_path = st.session_state.get("last_saved_path", "")
    if saved_path:
        st.caption(f"💾 Auto-saved to `{saved_path}`")

    tab_preview, tab_source = st.tabs(["📖 Reading view", "📝 Markdown source"])
    with tab_preview:
        st.markdown(st.session_state.generated_notes)
    with tab_source:
        st.code(st.session_state.generated_notes, language="markdown", wrap_lines=True)

    st.write("")
    col_dl, col_copy, col_new = st.columns(3)
    with col_dl:
        render_download_button(
            markdown=st.session_state.generated_notes,
            filename=generate_filename(st.session_state.generated_notes),
        )
    with col_copy:
        if st.button("📋 Copy", use_container_width=True):
            st.session_state.show_copy_box = not st.session_state.get(
                "show_copy_box", False
            )
    with col_new:
        if st.button("✨ New notes", use_container_width=True):
            st.session_state.generated_notes = ""
            st.session_state.show_copy_box = False
            st.rerun()

    if st.session_state.get("show_copy_box", False):
        st.text_area(
            "Press Ctrl/Cmd+A, then Ctrl/Cmd+C",
            value=st.session_state.generated_notes,
            height=200,
            key="copy_box",
        )

    _render_history()


def _render_history() -> None:
    history = st.session_state.get("history", [])
    if not history:
        return

    with st.expander(f"🕘 Recent notes ({len(history)})"):
        st.caption("Pick up where you left off — restoring replaces the view above.")
        for i, entry in enumerate(history[:10]):
            cols = st.columns([4, 1])
            with cols[0]:
                st.markdown(
                    f"**{entry.get('title', 'notes')}**  \n"
                    f"{entry.get('style', '')} · {entry.get('created_at', '')}"
                )
            with cols[1]:
                st.button(
                    "Open",
                    key=f"restore_{i}",
                    on_click=_restore_from_history,
                    args=(i,),
                    use_container_width=True,
                )
