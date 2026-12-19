"""UI access gate. The backend has no user model, so credentials come from environment variables."""
import hmac
import os

import streamlit as st

USER = os.getenv("BILLING_ADMIN_USER", "admin")
PASSWORD = os.getenv("BILLING_ADMIN_PASSWORD", "admin123")
USING_DEFAULTS = "BILLING_ADMIN_PASSWORD" not in os.environ


def is_authenticated() -> bool:
    return bool(st.session_state.get("auth_user"))


def sign_in(username: str, password: str) -> bool:
    ok = hmac.compare_digest(username.strip(), USER) & hmac.compare_digest(password, PASSWORD)
    if ok:
        st.session_state["auth_user"] = USER
    return ok


def sign_out() -> None:
    st.session_state.pop("auth_user", None)
