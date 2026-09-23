"""Generated notes output section UI component."""

import streamlit as st

from src.ui.download import render_download_button
from src.utils.helper import generate_filename


def _restore_from_history(index: int) -> None:
    history = st.session_state.get("history", [])
    if 0 <= index < len(history):
        st.session_state.generated_notes = history[index]["content"]


def render_output() -> None:
    """Render output toolbar, markdown preview / raw view, and download."""
    with st.container():
        st.subheader("📝 Generated Notes")

        if not st.session_state.generated_notes:
            st.info("Your generated Markdown notes will appear here.")
            _render_history()
            return

        # Output Action Bar
        col_toggle, col_clear = st.columns([3, 2])

        with col_toggle:
            view_mode = st.radio(
                "View Mode",
                options=["Preview", "Raw Markdown"],
                horizontal=True,
                index=0 if st.session_state.view_mode == "Preview" else 1,
                key="view_mode_radio",
            )
            st.session_state.view_mode = view_mode

        with col_clear:
            clear_clicked = st.button(
                "🗑️ Clear Generated Notes",
                use_container_width=True,
            )

        if clear_clicked:
            st.session_state.generated_notes = ""
            st.rerun()

        saved_path = st.session_state.get("last_saved_path", "")
        if saved_path:
            st.caption(f"💾 Saved to `{saved_path}`")

        st.divider()

        # Display Notes
        if st.session_state.view_mode == "Preview":
            st.markdown(st.session_state.generated_notes)
        else:
            st.code(
                st.session_state.generated_notes,
                language="markdown",
                wrap_lines=True,
            )

        with st.expander("📋 Copy raw Markdown"):
            st.text_area(
                "Copy from here",
                value=st.session_state.generated_notes,
                height=200,
                key="copy_box",
            )
            st.caption("Select all (Ctrl/Cmd+A) and copy.")

        st.divider()

        # Download Section
        filename = generate_filename(st.session_state.generated_notes)
        render_download_button(
            markdown=st.session_state.generated_notes,
            filename=filename,
        )

        _render_history()


def _render_history() -> None:
    history = st.session_state.get("history", [])
    if not history:
        return

    with st.expander(f"🕘 History ({len(history)})"):
        for i, entry in enumerate(history):
            cols = st.columns([4, 1])
            with cols[0]:
                st.markdown(
                    f"**{entry.get('title', 'notes')}**  \n"
                    f"`{entry.get('style', '')}` · "
                    f"`{entry.get('model', '')}` · "
                    f"{entry.get('created_at', '')}"
                )
            with cols[1]:
                st.button(
                    "Restore",
                    key=f"restore_{i}",
                    on_click=_restore_from_history,
                    args=(i,),
                    use_container_width=True,
                )
