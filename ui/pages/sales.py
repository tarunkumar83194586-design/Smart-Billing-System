from datetime import date, timedelta

import pandas as pd
import streamlit as st

from sales import Sales

from .. import components as c, data, feedback, tables, validators as v

PERIODS = ["All time", "Today", "Last 7 days", "This month", "This year"]


def _form(customers, row=None) -> None:
    editing = row is not None
    k = row.id if editing else "new"
    ids = customers["id"].tolist()
    names = dict(zip(customers["id"], customers["name"]))
    with st.form(f"sale_form_{k}", border=False):
        who = st.selectbox("Customer", ids, index=ids.index(row.customer_id) if editing and row.customer_id in ids else 0,
                           format_func=lambda i: f"{names[i]} (#{i})", key=f"sc_{k}")
        when = st.date_input("Sale date", value=row.date.date() if editing else date.today(), key=f"sd_{k}")
        amount = st.text_input(f"Total amount ({c.CURRENCY})", value=f"{row.total_amount:.2f}" if editing else "", placeholder=" ", key=f"sa_{k}")
        go = st.form_submit_button("Save changes" if editing else "Create sale", type="primary", width="stretch")
    if not go:
        return
    amount_v, err = v.money(amount, "Total amount")
    if err:
        return feedback.errors([err])
    if editing:  # strings keep update_Sales from skipping zero values
        ok, _ = feedback.run(Sales.update_Sales, int(row.id), str(who), str(when), str(amount_v), success=f"Invoice INV-{row.id:04d} updated.")
    else:
        ok, _ = feedback.run(Sales.insert_Sales, who, when, amount_v, success="Sale recorded.")
    if ok:
        st.rerun()


@st.dialog("New sale")
def _add_dialog(customers):
    _form(customers)


@st.dialog("Edit sale")
def _edit_dialog(customers, row):
    _form(customers, row)


@st.dialog("Delete sale?")
def _delete_dialog(row):
    st.write(f"**INV-{row.id:04d}** and its line items will be permanently removed.")
    a, b = st.columns(2)
    if b.button("Delete", type="primary", width="stretch", key="confirm_del_sale"):
        ok, _ = feedback.run(Sales.delete_Sales, int(row.id), success=f"INV-{row.id:04d} deleted.")
        if ok:
            st.session_state.pop("invoice_id", None)
            st.rerun()
    if a.button("Cancel", width="stretch", key="cancel_del_sale"):
        st.rerun()


def _invoice(row, customer: dict, items: pd.DataFrame) -> None:
    """Invoice paper (printable) next to an order-summary card."""
    paper, side = st.columns([2.4, 1])
    if items.empty:
        lines = '<tr><td colspan="4" class="sb-muted">No line items were recorded for this sale. The total below is the amount saved on the invoice.</td></tr>'
        subtotal = row.total_amount
    else:
        lines = "".join(f'<tr><td>{c.esc(r.name)}</td><td class="r num">{r.quantity}</td><td class="r num">{c.money(r.price)}</td><td class="r num">{c.money(r.price * r.quantity)}</td></tr>' for r in items.itertuples())
        subtotal = float((items["price"] * items["quantity"]).sum())
    with paper:
        c.md(
            f'<div class="sb-invoice"><div class="sb-inv-head"><div><div class="sb-muted">INVOICE</div><div class="sb-inv-no">INV-{row.id:04d}</div></div>'
            f'<div style="text-align:right"><b>SmartBill</b><div class="sb-muted">Smart Billing System</div>{c.badge("Completed", "success")}</div></div>'
            f'<div class="sb-inv-meta"><div><span>Billed to</span><b>{c.esc(customer["name"])}</b><div class="sb-muted">{c.esc(customer["contact"])}</div></div>'
            f'<div><span>Invoice date</span><b>{row.date:%d %B %Y}</b></div><div><span>Reference</span><b>#{row.id}</b></div></div>'
            f'<div class="sb-table-wrap" style="box-shadow:none"><table class="sb-table"><thead><tr><th>Item</th><th class="r">Qty</th><th class="r">Unit price</th><th class="r">Amount</th></tr></thead><tbody>{lines}</tbody></table></div>'
            f'<div style="text-align:right;margin-top:1.2rem"><span class="sb-muted">Total due</span><div class="sb-inv-no">{c.money(row.total_amount)}</div></div></div>'
        )
    with side:
        c.md(
            f'<div class="sb-summary"><h3>Order summary</h3><div><span>Customer</span><span>{c.esc(customer["name"])}</span></div>'
            f'<div><span>Date</span><span>{row.date:%d %b %Y}</span></div><div><span>Line items</span><span>{len(items)}</span></div>'
            f'<div><span>Items subtotal</span><span>{c.money(subtotal)}</span></div><div><span>Payment</span><span>Completed</span></div>'
            f'<div class="tot"><span>Total</span><span>{c.money(row.total_amount)}</span></div></div>'
        )
        c.md('<div style="margin:.8rem 0 .6rem"><button type="button" class="sb-btn primary sb-print" style="width:100%;justify-content:center">🖨 Print invoice</button></div>')
        if st.button("Close invoice", width="stretch", key="close_invoice"):
            st.session_state.pop("invoice_id", None)
            st.rerun()


def render() -> None:
    action = c.page_header("Sales & Invoices", "Track every sale and open printable invoices.")
    bundle = data.load()
    if bundle is None:
        return c.empty_state("Database not initialised", "Open the Dashboard and click “Initialise database”.", "database")
    customers, sales = bundle["customers"], bundle["sales"]
    if action.button("New sale", icon=":material/add:", type="primary", width="stretch", key="add_sale"):
        if customers.empty:
            feedback.flash("error", "Add a customer before creating a sale.")
            st.rerun()
        _add_dialog(customers)

    names = dict(zip(customers["id"], customers["name"]))
    contacts = dict(zip(customers["id"], customers["contact"]))
    invoice_id = st.session_state.get("invoice_id")
    match = sales[sales["id"] == invoice_id] if invoice_id else sales.iloc[0:0]
    if not match.empty:
        row = next(match.itertuples())
        _invoice(row, {"name": names.get(row.customer_id, f"Customer #{row.customer_id}"), "contact": contacts.get(row.customer_id, "—")}, data.sale_items(int(row.id)))
        st.divider()

    q = (st.session_state.get("global_q") or "").strip().lower()
    f1, f2, f3 = st.columns([2, 2, 1])
    period = f1.selectbox("Period", PERIODS, label_visibility="collapsed")
    who = f2.selectbox("Customer filter", [0] + customers["id"].tolist(), label_visibility="collapsed", format_func=lambda i: "All customers" if i == 0 else names[i])
    size = f3.selectbox("Rows", [10, 25, 50], label_visibility="collapsed", format_func=lambda n: f"{n} / page")

    today = pd.Timestamp(date.today())
    start_of = {"Today": today, "Last 7 days": today - timedelta(days=6), "This month": today.replace(day=1), "This year": today.replace(month=1, day=1)}
    df = sales if period == "All time" else sales[sales["date"] >= start_of[period]]
    if who:
        df = df[df["customer_id"] == who]
    if q:
        label = "inv-" + df["id"].astype(str).str.zfill(4) + " " + df["customer_id"].map(names).fillna("")
        df = df[label.str.lower().str.contains(q, regex=False)]

    if df.empty:
        return c.empty_state("No sales found", "Adjust the period, customer or search." if (q or who or period != "All time") else "Create your first sale to generate an invoice.", "orders")
    start, end = c.paginate(len(df), "sales_page", size, (q, period, who, size))
    page = df.iloc[start:end]
    tables.sales(page, names)

    with st.container(key="manage"):
        pick, view, edit, delete = st.columns([4, 1.3, 1, 1], vertical_alignment="center")
        chosen = pick.selectbox("Select invoice", page["id"].tolist(), index=None, placeholder="Select an invoice to view, edit or delete…",
                                format_func=lambda i: f"INV-{i:04d} · {c.money(page.loc[page['id'] == i, 'total_amount'].iloc[0])}", label_visibility="collapsed", key="sale_pick")
        row = next(page[page["id"] == chosen].itertuples(), None) if chosen else None
        if view.button("View invoice", icon=":material/receipt_long:", disabled=row is None, width="stretch", key="view_invoice"):
            st.session_state["invoice_id"] = int(row.id)
            st.rerun()
        if edit.button("Edit", icon=":material/edit:", disabled=row is None, width="stretch", key="edit_sale"):
            _edit_dialog(customers, row)
        if delete.button("Delete", icon=":material/delete:", disabled=row is None, width="stretch", key="delete_sale"):
            _delete_dialog(row)
