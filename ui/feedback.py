"""Toast messages and a safe wrapper around backend calls."""
from __future__ import annotations

import html

import streamlit as st
from Database import conn

_TICK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10" opacity=".35"/><path class="tick" d="m7.5 12.5 3 3 6-7"/></svg>'
_CROSS = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><circle cx="12" cy="12" r="10" opacity=".35"/><path d="m15 9-6 6M9 9l6 6"/></svg>'


def flash(kind: str, message: str) -> None:
    """Queue a toast; it survives st.rerun() and is drawn by show_flash() on the next run."""
    st.session_state["_flash"] = (kind, message)


def show_flash() -> None:
    item = st.session_state.pop("_flash", None)
    if item:
        kind, message = item
        tone = "success" if kind == "success" else "danger"
        st.markdown(
            f'<div class="sb-toast {kind} tone-{tone}" role="status" aria-live="polite">{_TICK if kind == "success" else _CROSS}<span>{html.escape(message)}</span></div>',
            unsafe_allow_html=True,
        )


def friendly(exc: Exception) -> str:
    name = type(exc).__name__
    if name == "UndefinedTable":
        return "Database tables are missing. Initialise them from the Dashboard."
    if name == "ForeignKeyViolation":
        return "That record is linked to other data and can't be saved this way."
    return (str(exc).strip().splitlines() or [name])[0][:140]


def run(action, *args, success: str | None = None):
    """Call a backend method. On failure roll back the shared connection so later queries still work."""
    try:
        result = action(*args)
    except Exception as exc:  # noqa: BLE001 - surfaced to the user as a toast
        try:
            conn.rollback()
        except Exception:  # noqa: BLE001
            pass
        flash("error", friendly(exc))
        return False, None
    st.cache_data.clear()
    if success:
        flash("success", success)
    return True, result


def errors(messages: list[str]) -> None:
    if messages:
        st.markdown("".join(f'<div class="sb-error" role="alert">⚠ {html.escape(m)}</div>' for m in messages), unsafe_allow_html=True)
