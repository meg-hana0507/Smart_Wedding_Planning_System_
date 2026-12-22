from pathlib import Path
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[2]
STYLE_CSS_PATH = BASE_DIR / "styles" / "style.css"


def apply_wedding_theme():
    """Apply the VowSphere Royal Editorial stylesheet across the application."""
    if STYLE_CSS_PATH.exists():
        css_content = STYLE_CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    else:
        st.warning(f"Theme stylesheet not found: {STYLE_CSS_PATH}")
