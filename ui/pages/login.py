import streamlit as st

from .. import auth, components as c, feedback

_ILLUSTRATION = (
    '<svg viewBox="0 0 360 200" width="100%" role="img" aria-label="Invoice and growth chart illustration">'
    '<rect x="28" y="24" width="150" height="160" rx="16" fill="#fff" opacity=".96"/>'
    '<rect x="46" y="46" width="70" height="9" rx="4.5" fill="#2563EB"/><rect x="46" y="68" width="112" height="6" rx="3" fill="#CBD5E1"/>'
    '<rect x="46" y="84" width="96" height="6" rx="3" fill="#CBD5E1"/><rect x="46" y="100" width="104" height="6" rx="3" fill="#CBD5E1"/>'
    '<rect x="46" y="136" width="112" height="30" rx="10" fill="#DBEAFE"/><text x="58" y="156" font-size="14" font-weight="700" fill="#1D4ED8" font-family="Inter,sans-serif">PAID</text>'
    '<rect x="196" y="58" width="136" height="126" rx="16" fill="#fff" opacity=".18"/>'
    '<rect x="212" y="122" width="20" height="46" rx="6" fill="#fff" opacity=".6"/><rect x="242" y="98" width="20" height="70" rx="6" fill="#fff" opacity=".8"/>'
    '<rect x="272" y="74" width="20" height="94" rx="6" fill="#fff"/><path d="M212 100 244 76l28 12 42-34" fill="none" stroke="#6EE7B7" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="314" cy="54" r="7" fill="#6EE7B7"/></svg>'
)


@st.dialog("Reset your password")
def _forgot():
    st.write("Accounts are managed by your administrator. To change the password, set the **BILLING_ADMIN_PASSWORD** environment variable and restart the app.")
    st.caption("Username can be changed with BILLING_ADMIN_USER.")


def render() -> None:
    c.md("<style>[data-testid=stSidebar],[data-testid=stSidebarCollapsedControl]{display:none}</style>")
    brand, form = st.columns([1.15, 1], gap="large")
    with brand:
        c.md(f'<div class="sb-brand-panel"><b style="font-size:1.1rem;letter-spacing:.02em">◼ SmartBill</b><h2>Billing that feels effortless.</h2>'
             f'<p>Create invoices, track stock and understand your revenue in one calm workspace.</p>{_ILLUSTRATION}'
             f'<ul><li>Live revenue &amp; sales dashboards</li><li>Printable invoices in one click</li><li>Customer and inventory insights</li></ul></div>')
    with form:
        with st.container(key="login_card", border=True):
            c.md('<h1 class="sb-title">Welcome back 👋</h1><div class="sb-sub" style="margin-bottom:1.2rem">Sign in to continue to your dashboard.</div>')
            with st.form("login", border=False):
                user = st.text_input("Username", value=st.query_params.get("user", ""), placeholder=" ")
                pwd = st.text_input("Password", type="password", placeholder=" ")
                remember = st.checkbox("Remember me", value=bool(st.query_params.get("user")))
                go = st.form_submit_button("Sign in", type="primary", width="stretch")
            if go:
                if not user.strip() or not pwd:
                    feedback.errors(["Enter both your username and password."])
                elif auth.sign_in(user, pwd):
                    if remember:
                        st.query_params["user"] = user.strip()
                    else:
                        st.query_params.pop("user", None)
                    st.rerun()
                else:
                    feedback.errors(["Incorrect username or password."])
            if st.button("Forgot password?", type="tertiary", key="forgot"):
                _forgot()
            if auth.USING_DEFAULTS:
                c.md(f'<div class="sb-hint">Demo login: <b>{auth.USER}</b> / <b>{auth.PASSWORD}</b>. Set BILLING_ADMIN_PASSWORD to change it.</div>')
