import streamlit as st

from .. import charts, components as c, data, feedback, tables


def _chart(title: str, hint: str, fig, empty: str) -> None:
    with st.container(border=True):
        c.card_title(title, hint)
        if fig is None:
            c.empty_state("No data yet", empty)
        else:
            st.plotly_chart(fig, width="stretch", config=charts.CONFIG, theme=None)


def render() -> None:
    c.page_header("Dashboard", "Here's what's happening with your business today.")
    slot = st.empty()
    slot.markdown(c.skeleton_grid(), unsafe_allow_html=True)
    bundle = data.load()
    slot.empty()
    if bundle is None:
        if c.setup_card():
            ok, _ = feedback.run(data.initialize_tables, success="Database initialised.")
            st.rerun()
        return

    k = data.kpis(bundle)
    c.kpi_grid([
        c.stat_card("Total revenue", k["revenue"], "revenue", "primary", prefix=c.CURRENCY, decimals=2, note="all time"),
        c.stat_card("Orders", k["orders"], "orders", "violet", note="invoices created"),
        c.stat_card("Products", k["products"], "products", "warning", note="in catalogue"),
        c.stat_card("Customers", k["customers"], "customers", "info", note="registered"),
        c.stat_card("Today's sales", k["today"], "today", "success", prefix=c.CURRENCY, decimals=2, note="so far today"),
        c.stat_card("Monthly sales", k["month"], "month", "primary", prefix=c.CURRENCY, decimals=2, note="vs last month", delta=k["month_delta"]),
    ])

    sales = bundle["sales"]
    left, right = st.columns(2)
    with left:
        _chart("Monthly sales", "Last 6 months", charts.monthly_sales(sales), "Record a sale to see monthly totals.")
    with right:
        _chart("Revenue", "Last 30 days", charts.revenue_trend(sales), "Daily revenue appears here once sales exist.")
    left, right = st.columns(2)
    with left:
        _chart("Top products", "By units sold", charts.top_products(data.top_products()), "Top sellers appear once sale items are recorded.")
    with right:
        _chart("Customer growth", "Cumulative, by first purchase", charts.customer_growth(sales), "Growth appears after the first sale.")

    c.card_title("Recent invoices", "Latest 5")
    if sales.empty:
        c.empty_state("No invoices yet", "Create your first sale from the Sales & Invoices page.", "orders")
    else:
        names = dict(zip(bundle["customers"]["id"], bundle["customers"]["name"]))
        tables.sales(sales.head(5), names)
