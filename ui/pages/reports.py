from datetime import date

import streamlit as st

from .. import charts, components as c, data


def render() -> None:
    c.page_header("Reports", "Analyse sales for any date range and export the results.")
    bundle = data.load()
    if bundle is None:
        return c.empty_state("Database not initialised", "Open the Dashboard and click “Initialise database”.", "database")

    today = date.today()
    a, b, _ = st.columns([1, 1, 2])
    start = a.date_input("From", value=today.replace(day=1), key="rep_from")
    end = b.date_input("To", value=today, key="rep_to")
    if start > end:
        return st.error("“From” must be on or before “To”.")

    sales, customers = bundle["sales"], bundle["customers"]
    span = sales[(sales["date"] >= str(start)) & (sales["date"] <= str(end))]
    total = data.sales_total(start, end)  # Sales.total_Sales_by_date: the existing backend analytic
    count = len(span)
    c.kpi_grid([
        c.stat_card("Sales in period", total, "revenue", "primary", prefix=c.CURRENCY, decimals=2, note=f"{start:%d %b} – {end:%d %b %Y}"),
        c.stat_card("Invoices", count, "orders", "violet", note="in selected period"),
        c.stat_card("Average invoice", total / count if count else 0.0, "month", "success", prefix=c.CURRENCY, decimals=2, note="per invoice"),
    ])

    left, right = st.columns(2)
    with left, st.container(border=True):
        c.card_title("Daily sales", f"{start:%d %b} – {end:%d %b}")
        fig = charts.range_trend(span, start, end)
        if fig is None:
            c.empty_state("No sales in this period", "Pick a wider date range.")
        else:
            st.plotly_chart(fig, width="stretch", config=charts.CONFIG, theme=None)
    with right, st.container(border=True):
        c.card_title("Top products", "By units sold, all time")
        fig = charts.top_products(data.top_products())
        if fig is None:
            c.empty_state("No product data", "Appears once sale items are recorded.")
        else:
            st.plotly_chart(fig, width="stretch", config=charts.CONFIG, theme=None)

    c.card_title("Sales by customer", "Selected period")
    if span.empty:
        return c.empty_state("Nothing to report", "There are no sales between these dates.", "orders")
    names = dict(zip(customers["id"], customers["name"]))
    grouped = span.groupby("customer_id")["total_amount"].agg(orders="count", spent="sum").sort_values("spent", ascending=False)
    rows = [[f'<div class="sb-cell">{c.avatar(names.get(i, f"Customer #{i}"), 32)}<span>{c.esc(names.get(i, f"Customer #{i}"))}</span></div>',
             f"{int(r.orders)}", c.money(r.spent), f"{r.spent / total * 100:.1f}%" if total else "—"] for i, r in grouped.iterrows()]
    c.table([("Customer", ""), ("Invoices", "r num"), ("Total", "r num"), ("Share", "r num")], rows)

    export = span.assign(invoice=span["id"].map(lambda i: f"INV-{i:04d}"), customer=span["customer_id"].map(names),
                         date=span["date"].dt.strftime("%Y-%m-%d"))[["invoice", "customer", "date", "total_amount"]]
    st.download_button("Download CSV", export.to_csv(index=False).encode("utf-8"), f"sales_{start}_{end}.csv", "text/csv", icon=":material/download:", key="rep_csv")
