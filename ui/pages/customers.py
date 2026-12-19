import streamlit as st

from customers import Customers

from .. import components as c, data, feedback, tables, validators as v


def _form(row=None) -> None:
    editing = row is not None
    k = row.id if editing else "new"
    with st.form(f"customer_form_{k}", border=False):
        name = st.text_input("Full name", value=row.name if editing else "", placeholder=" ", key=f"cn_{k}")
        contact = st.text_input("Contact number", value=row.contact if editing else "", placeholder=" ", key=f"cc_{k}")
        go = st.form_submit_button("Save changes" if editing else "Add customer", type="primary", width="stretch")
    if not go:
        return
    (name, e1), (contact, e2) = v.required(name, "Full name"), v.phone(contact)
    problems = [e for e in (e1, e2) if e]
    if problems:
        return feedback.errors(problems)
    if editing:
        ok, _ = feedback.run(Customers.update_customer, int(row.id), v.sql_quote(name), contact, success=f"{name} updated.")
    else:
        ok, _ = feedback.run(Customers.insert_customer, name, contact, success=f"{name} added as a customer.")
    if ok:
        st.rerun()


@st.dialog("Add customer")
def _add_dialog():
    _form()


@st.dialog("Edit customer")
def _edit_dialog(row):
    _form(row)


@st.dialog("Delete customer?")
def _delete_dialog(row, orders: int):
    extra = f" Their **{orders} sale{'s' if orders != 1 else ''}** will be deleted as well." if orders else ""
    st.write(f"**{row.name}** will be permanently removed.{extra}")
    a, b = st.columns(2)
    if b.button("Delete", type="primary", width="stretch", key="confirm_del_customer"):
        ok, _ = feedback.run(Customers.delete_customer, int(row.id), success=f"{row.name} deleted.")
        if ok:
            st.rerun()
    if a.button("Cancel", width="stretch", key="cancel_del_customer"):
        st.rerun()


def render() -> None:
    action = c.page_header("Customers", "Everyone you bill, with their purchase history.")
    if action.button("Add customer", icon=":material/person_add:", type="primary", width="stretch", key="add_customer"):
        _add_dialog()
    bundle = data.load()
    if bundle is None:
        return c.empty_state("Database not initialised", "Open the Dashboard and click “Initialise database”.", "database")
    stats = data.customer_stats(bundle)
    df = bundle["customers"].join(stats, on="id")
    q = (st.session_state.get("global_q") or "").strip().lower()

    f1, f2, f3 = st.columns([2, 2, 1])
    show = f1.selectbox("Filter", ["All customers", "With orders", "No orders yet"], label_visibility="collapsed")
    sort = f2.selectbox("Sort", ["Newest first", "Name A–Z", "Top spenders"], label_visibility="collapsed")
    size = f3.selectbox("Rows", [10, 25, 50], label_visibility="collapsed", format_func=lambda n: f"{n} / page")

    if q:
        df = df[(df["name"] + " " + df["contact"] + " " + df["id"].astype(str)).str.lower().str.contains(q, regex=False)]
    df = df[{"All customers": df["orders"] >= 0, "With orders": df["orders"] > 0, "No orders yet": df["orders"] == 0}[show]]
    df = {"Newest first": df.sort_values("id", ascending=False), "Name A–Z": df.sort_values("name", key=lambda s: s.str.lower()),
          "Top spenders": df.sort_values("spent", ascending=False)}[sort]

    if df.empty:
        return c.empty_state("No customers found", "Try a different search or filter." if (q or show != "All customers") else "Add your first customer to start creating invoices.", "customers")
    start, end = c.paginate(len(df), "customers_page", size, (q, show, sort, size))
    page = df.iloc[start:end]
    tables.customers(page, stats)

    with st.container(key="manage"):
        pick, edit, delete = st.columns([4, 1, 1], vertical_alignment="center")
        chosen = pick.selectbox("Select customer", page["id"].tolist(), index=None, placeholder="Select a customer to edit or delete…",
                                format_func=lambda i: f"#{i} · {page.loc[page['id'] == i, 'name'].iloc[0]}", label_visibility="collapsed", key="customer_pick")
        row = next(page[page["id"] == chosen].itertuples(), None) if chosen else None
        if edit.button("Edit", icon=":material/edit:", disabled=row is None, width="stretch", key="edit_customer"):
            _edit_dialog(row)
        if delete.button("Delete", icon=":material/delete:", disabled=row is None, width="stretch", key="delete_customer"):
            _delete_dialog(row, int(row.orders))
