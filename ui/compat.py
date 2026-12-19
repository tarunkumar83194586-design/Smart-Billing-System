"""Streamlit version compatibility.

The UI uses newer Streamlit features (width="stretch", container keys, widget icons, ...). Older installs raise
TypeError on those keyword arguments, which is what produced a blank/half-rendered page. `install()` makes every
widget call tolerant: unsupported keyword arguments are translated (width -> use_container_width) or dropped, so the
same code runs on every version from MIN_VERSION up to the latest.
"""
from __future__ import annotations

import functools
import inspect
import re

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

MIN_VERSION = (1, 37, 0)  # st.navigation + st.Page(icon=":material/..:") + st.dialog
VERSION = tuple(int(n) for n in (re.findall(r"\d+", st.__version__) + ["0", "0"])[:3])

_PATCHED = ("button", "form_submit_button", "text_input", "text_area", "selectbox", "popover", "columns",
            "container", "form", "plotly_chart", "download_button", "checkbox", "date_input")


def require() -> None:
    """Stop with a visible, plain message (no custom CSS needed) when Streamlit is too old."""
    if VERSION < MIN_VERSION:
        need = ".".join(map(str, MIN_VERSION))
        st.error(f"Smart Billing needs Streamlit {need} or newer, but {st.__version__} is installed.")
        st.code("pip install --upgrade streamlit", language="bash")
        st.stop()


def _tolerant(original):
    params = inspect.signature(original).parameters
    takes_any = any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values())

    @functools.wraps(original)
    def wrapper(self, *args, **kwargs):
        if kwargs.get("width") == "stretch" and "width" not in params:
            kwargs.pop("width")
            if "use_container_width" in params:
                kwargs["use_container_width"] = True
        if kwargs.get("type") == "tertiary" and VERSION < (1, 40, 0):
            kwargs["type"] = "secondary"
        if not takes_any:
            kwargs = {k: v for k, v in kwargs.items() if k in params}
        return original(self, *args, **kwargs)

    wrapper._sb_patched = True
    return wrapper


def install() -> None:
    """Idempotent: Streamlit re-executes app.py on every interaction, but patching must happen once."""
    for name in _PATCHED:
        method = getattr(DeltaGenerator, name, None)
        if method is not None and not getattr(method, "_sb_patched", False):
            setattr(DeltaGenerator, name, _tolerant(method))
        if hasattr(st, name):  # module-level aliases (st.button...) were bound before patching
            setattr(st, name, getattr(st._main, name))
    if not hasattr(DeltaGenerator, "popover"):  # Streamlit < 1.31
        DeltaGenerator.popover = lambda self, label, **kw: self.expander(label)
        st.popover = st._main.popover
    if not hasattr(st, "dialog") and hasattr(st, "experimental_dialog"):
        st.dialog = st.experimental_dialog
    if not hasattr(st, "logo"):
        st.logo = lambda *a, **k: None
    elif not getattr(st.logo, "_sb_patched", False):  # st.logo(size=...) is newer than st.logo itself
        original, params = st.logo, inspect.signature(st.logo).parameters

        def logo(*args, **kwargs):
            return original(*args, **{k: v for k, v in kwargs.items() if k in params})

        logo._sb_patched = True
        st.logo = logo
