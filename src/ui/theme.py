"""Minimal theme polish for a calm, focused UI."""

import streamlit as st


def inject_theme() -> None:
    """Inject lightweight CSS: readable width, clear steps, calm cards."""
    st.markdown(
        """
        <style>
        .block-container { max-width: 880px; padding-top: 2rem; }
        h1 { letter-spacing: -0.02em; }
        .step-badge {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #6b7280;
            margin-bottom: 0.25rem;
        }
        .hero-sub { color: #4b5563; font-size: 1.02rem; margin-top: -0.5rem; }
        .stButton > button[kind="primary"] { font-weight: 600; }
        [data-testid="stStatusWidget"] { border-radius: 12px; }
        code { font-size: 0.85em; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def step_badge(text: str) -> None:
    """Render a small uppercase step label."""
    st.markdown(f"<span class='step-badge'>{text}</span>", unsafe_allow_html=True)
