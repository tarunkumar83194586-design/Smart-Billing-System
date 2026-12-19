"""App chrome: sticky top bar (search, clock, theme switch, notifications, profile) and sidebar footer."""
from datetime import date, datetime

import streamlit as st

from . import auth, components as c, data, theme


def _notifications() -> list[tuple[str, str, str]]:
    bundle = data.load()
    if not bundle:
        return []
    items = []
    products, sales = bundle["products"], bundle["sales"]
    for r in products[products["quantity"] <= 0].head(3).itertuples():
        items.append(("danger", f"{r.name} is out of stock", "Restock needed"))
    for r in products[(products["quantity"] > 0) & (products["quantity"] <= data.LOW_STOCK)].head(4).itertuples():
        items.append(("warning", f"{r.name} is running low", f"Only {r.quantity} left"))
    today = int((sales["date"].dt.date == date.today()).sum())
    if today:
        items.append(("success", f"{today} sale{'s' if today != 1 else ''} recorded today", "Nice work"))
    return items


def topbar() -> None:
    notes = _notifications()
    if notes:
        st.markdown(f'<style>.st-key-notif button{{--n:"{min(len(notes), 9)}"}}</style>', unsafe_allow_html=True)
    with st.container(key="topbar"):
        search, clock, mode, bell, user = st.columns([5, 2.2, .7, .7, 1.9], vertical_alignment="center")
        search.text_input("Search", key="global_q", placeholder="Search products, customers, invoices…   Press /", label_visibility="collapsed", icon=":material/search:")
        clock.markdown(f'<div class="sb-clock" data-clock aria-live="off"><b>{datetime.now():%H:%M:%S}</b>{datetime.now():%a, %d %b %Y}</div>', unsafe_allow_html=True)
        mode.button("", key="theme_btn", icon=":material/light_mode:" if theme.current() == "dark" else ":material/dark_mode:",
                    on_click=theme.toggle, help="Switch light / dark theme", width="stretch")
        with bell.container(key="notif"):
            with st.popover("", icon=":material/notifications:", help="Notifications", width="stretch"):
                st.markdown("**Notifications**")
                if notes:
                    c.md("".join(f'<div class="sb-note tone-{t}"><i></i><div><b>{c.esc(a)}</b><br><span class="sb-muted">{c.esc(b)}</span></div></div>' for t, a, b in notes))
                else:
                    st.caption("You're all caught up.")
        with user.popover(st.session_state.get("auth_user", "admin").title(), icon=":material/account_circle:", width="stretch"):
            st.caption("Signed in as administrator")
            st.button("Sign out", icon=":material/logout:", on_click=auth.sign_out, width="stretch", key="signout")


def sidebar_footer() -> None:
    name = st.session_state.get("auth_user", "admin").title()
    with st.sidebar:
        c.md(f'<div class="sb-user">{c.avatar(name, 36)}<div><b>{c.esc(name)}</b><span>Administrator</span></div></div>')
