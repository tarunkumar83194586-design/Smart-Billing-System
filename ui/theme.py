"""Design tokens + CSS injection. Light/dark is a token swap, so widgets never need two stylesheets."""
import re
from pathlib import Path

import streamlit as st

_CSS = (Path(__file__).parent / "styles" / "app.css").read_text(encoding="utf-8")
_FONT = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');"

LIGHT = dict(
    scheme="light", bg="#F8FAFC", solid="#FFFFFF", glass="rgba(255,255,255,.72)", glass2="rgba(255,255,255,.92)",
    border="rgba(15,23,42,.08)", border2="rgba(15,23,42,.16)", text="#0F172A", muted="#64748B",
    hover="rgba(37,99,235,.07)", zebra="rgba(15,23,42,.025)", grid="rgba(15,23,42,.07)",
    shadow="0 1px 2px rgba(15,23,42,.04),0 8px 24px rgba(15,23,42,.06)", shadow_lg="0 14px 40px rgba(37,99,235,.18)",
)
DARK = dict(
    scheme="dark", bg="#0F172A", solid="#1E293B", glass="rgba(30,41,59,.62)", glass2="rgba(22,32,52,.92)",
    border="rgba(148,163,184,.14)", border2="rgba(148,163,184,.28)", text="#E2E8F0", muted="#94A3B8",
    hover="rgba(59,130,246,.16)", zebra="rgba(148,163,184,.05)", grid="rgba(148,163,184,.12)",
    shadow="0 1px 2px rgba(0,0,0,.3),0 8px 24px rgba(0,0,0,.28)", shadow_lg="0 14px 40px rgba(0,0,0,.45)",
)


def current() -> str:
    return st.session_state.setdefault("theme", "light")


def toggle() -> None:
    st.session_state["theme"] = "dark" if current() == "light" else "light"


def tokens() -> dict:
    return DARK if current() == "dark" else LIGHT


def inject() -> None:
    variables = ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in tokens().items())
    css = re.sub(r"/\*.*?\*/", "", _CSS, flags=re.S)
    css = re.sub(r"\n\s*", "", css)  # one line: keeps Markdown from treating CSS as text blocks
    st.markdown(f"<style>{_FONT}:root{{{variables}}}{css}</style>", unsafe_allow_html=True)
