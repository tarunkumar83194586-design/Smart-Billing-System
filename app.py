"""Smart Billing System: Streamlit entry point.

Run with:  streamlit run app.py
The backend modules (Database, customers, products, sales, salesIteam) are used as-is; this file only wires the UI.
"""
from datetime import date  # noqa: F401  (kept from the original imports)
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="SmartBill · Smart Billing System", page_icon="🧾", layout="wide", initial_sidebar_state="expanded")

from ui import compat  # noqa: E402

compat.require()  # clear on-screen message instead of a blank page on very old Streamlit
compat.install()  # make newer widget arguments safe on older versions

from ui import auth, behaviors, components as c, feedback, layout, theme  # noqa: E402

theme.inject()

try:  # same import as the original app.py; fail gracefully if PostgreSQL isn't reachable
    from Database import conn  # noqa: F401
    from customers import Customers  # noqa: F401
    from products import Product  # noqa: F401
    from sales import Sales  # noqa: F401
    from salesIteam import SaleItems  # noqa: F401
except Exception as exc:  # noqa: BLE001
    c.empty_state("Can't reach the database", "Check that PostgreSQL is running and the credentials in Database.py are correct.", "database")
    st.code(str(exc).strip(), language="text")
    st.stop()

from ui.pages import customers, dashboard, login, products, reports, sales  # noqa: E402

if not auth.is_authenticated():
    login.render()
    behaviors.inject()
    st.stop()

assets = Path(__file__).parent / "ui" / "assets"
st.logo(str(assets / "logo.svg"), icon_image=str(assets / "icon.svg"), size="large")

navigation = st.navigation([
    st.Page(dashboard.render, title="Dashboard", icon=":material/dashboard:", url_path="dashboard", default=True),
    st.Page(products.render, title="Products", icon=":material/inventory_2:", url_path="products"),
    st.Page(customers.render, title="Customers", icon=":material/group:", url_path="customers"),
    st.Page(sales.render, title="Sales & Invoices", icon=":material/receipt_long:", url_path="sales"),
    st.Page(reports.render, title="Reports", icon=":material/bar_chart:", url_path="reports"),
])
layout.sidebar_footer()
layout.topbar()
navigation.run()
feedback.show_flash()
behaviors.inject()
