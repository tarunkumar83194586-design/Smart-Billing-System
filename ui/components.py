"""Reusable HTML building blocks. All user data is escaped; markup is emitted without indentation/blank lines
so Streamlit's Markdown parser keeps it as raw HTML."""
import hashlib
import html
import os

import streamlit as st

CURRENCY = os.getenv("BILLING_CURRENCY", "₹")
esc = html.escape

_ICONS = {
    "revenue": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "orders": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "products": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5M12 22V12"/>',
    "customers": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "today": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    "month": '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5M3 12a9 3 0 0 0 18 0"/>',
}
_GRADIENTS = [("#2563EB", "#60A5FA"), ("#10B981", "#6EE7B7"), ("#F59E0B", "#FCD34D"), ("#8B5CF6", "#C4B5FD"), ("#EF4444", "#FCA5A5"), ("#06B6D4", "#67E8F9")]


def money(value) -> str:
    return f"{CURRENCY}{float(value):,.2f}"


def icon(name: str, size: int = 22) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICONS[name]}</svg>')


def md(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def page_header(title: str, subtitle: str):
    """Renders the title block and returns the right-hand column for page actions."""
    left, right = st.columns([3, 1], vertical_alignment="center")
    left.markdown(f'<div class="sb-head"><h1 class="sb-title">{esc(title)}</h1><div class="sb-sub">{esc(subtitle)}</div></div>', unsafe_allow_html=True)
    return right


def card_title(title: str, hint: str = "") -> None:
    md(f'<div class="sb-card-title"><span style="color:inherit;font-size:1rem;font-weight:600">{esc(title)}</span><span>{esc(hint)}</span></div>')


def avatar(name: str, size: int = 38) -> str:
    parts = (name or "?").split()
    initials = "".join(p[0] for p in parts[:2]).upper() or "?"
    a, b = _GRADIENTS[int(hashlib.md5(name.encode()).hexdigest(), 16) % len(_GRADIENTS)]
    return (f'<span class="sb-avatar" style="width:{size}px;height:{size}px;font-size:{size * .36:.0f}px;'
            f'background:linear-gradient(135deg,{a},{b})" aria-hidden="true">{esc(initials)}</span>')


def badge(text: str, tone: str = "primary") -> str:
    return f'<span class="sb-badge tone-{tone}"><i></i>{esc(text)}</span>'


def stat_card(label, value, icon_name, tone="primary", *, prefix="", decimals=0, note="", delta=None) -> str:
    chip = ""
    if delta is not None:
        chip = f'<span class="sb-delta {"up" if delta >= 0 else "down"}">{"↑" if delta >= 0 else "↓"} {abs(delta):.1f}%</span>'
    return (f'<div class="sb-kpi tone-{tone}"><div class="sb-kpi-top"><span class="sb-kpi-label">{esc(label)}</span>'
            f'<span class="sb-kpi-icon">{icon(icon_name)}</span></div>'
            f'<div class="sb-kpi-value" data-count="{value}" data-decimals="{decimals}" data-prefix="{esc(prefix)}">{prefix}{value:,.{decimals}f}</div>'
            f'<div class="sb-kpi-foot">{chip}<span>{esc(note)}</span></div></div>')


def kpi_grid(cards: list[str]) -> None:
    md(f'<div class="sb-kpi-grid">{"".join(cards)}</div>')


def skeleton_grid(n: int = 6) -> str:
    return f'<div class="sb-kpi-grid">{"".join(["<div class=sb-skeleton></div>"] * n)}</div>'


def empty_state(title: str, text: str, icon_name: str = "inbox") -> None:
    md(f'<div class="sb-empty"><div class="sb-empty-ic">{icon(icon_name, 32)}</div><b>{esc(title)}</b><span>{esc(text)}</span></div>')


def table(columns: list[tuple[str, str]], rows: list[list[str]]) -> None:
    """columns: [(label, css_class)], rows: pre-rendered HTML cells."""
    head = "".join(f'<th scope="col" class="{c}">{esc(label)}</th>' for label, c in columns)
    body = "".join("<tr>" + "".join(f'<td class="{columns[i][1]}">{cell}</td>' for i, cell in enumerate(row)) + "</tr>" for row in rows)
    md(f'<div class="sb-table-wrap" tabindex="0" role="region" aria-label="Data table"><table class="sb-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def paginate(total: int, key: str, size: int, signature) -> tuple[int, int]:
    """Renders the pager and returns (start, end). Resets to page 1 whenever filters change."""
    if st.session_state.get(f"{key}_sig") != signature:
        st.session_state[key], st.session_state[f"{key}_sig"] = 0, signature
    pages = max(1, -(-total // size))
    page = min(st.session_state.get(key, 0), pages - 1)
    start, end = page * size, min(total, page * size + size)

    def go(delta):
        st.session_state[key] = page + delta

    info, prev, nxt = st.columns([4, 1.3, 1.3], vertical_alignment="center")
    info.markdown(f'<div class="sb-pager">Showing {start + 1 if total else 0}–{end} of {total} · Page {page + 1} of {pages}</div>', unsafe_allow_html=True)
    prev.button("Previous", key=f"{key}_prev", icon=":material/chevron_left:", disabled=page == 0, on_click=go, args=(-1,), width="stretch")
    nxt.button("Next", key=f"{key}_next", icon=":material/chevron_right:", disabled=page >= pages - 1, on_click=go, args=(1,), width="stretch")
    return start, end


def setup_card() -> bool:
    """Shown when tables are missing. Returns True when the user clicked Initialise."""
    empty_state("Let's set up your database", "The billing tables haven't been created yet. One click creates customers, products, sales and sale items.", "database")
    _, mid, _ = st.columns([1, 1, 1])
    return mid.button("Initialise database", type="primary", width="stretch", key="init_db")
