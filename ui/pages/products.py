import streamlit as st

from products import Product

from .. import components as c, data, feedback, tables, validators as v


def _form(row=None) -> None:
    editing = row is not None
    k = row.id if editing else "new"
    with st.form(f"product_form_{k}", border=False):
        name = st.text_input("Product name", value=(row.name or "") if editing else "", placeholder=" ", key=f"pn_{k}")
        desc = st.text_area("Description", value=row.description if editing else "", placeholder=" ", height=96, key=f"pd_{k}")
        a, b = st.columns(2)
        price = a.text_input(f"Price ({c.CURRENCY})", value=f"{row.price:.2f}" if editing else "", placeholder=" ", key=f"pp_{k}")
        qty = b.text_input("Quantity in stock", value=str(row.quantity) if editing else "", placeholder=" ", key=f"pq_{k}")
        go = st.form_submit_button("Save changes" if editing else "Add product", type="primary", width="stretch")
    if not go:
        return
    (name, e1), (desc, e2) = v.required(name, "Product name"), v.required(desc, "Description", 2000)
    (price_v, e3), (qty_v, e4) = v.money(price, "Price"), v.whole(qty, "Quantity")
    problems = [e for e in (e1, e2, e3, e4) if e]
    if problems:
        return feedback.errors(problems)
    if editing:  # update_product skips falsy values, so pass strings ("0" is truthy) to allow zero stock/price
        ok, _ = feedback.run(Product.update_product, int(row.id), v.sql_quote(name), v.sql_quote(desc), str(price_v), str(qty_v), success=f"“{name}” updated.")
    else:
        ok, _ = feedback.run(Product.insert_product, name, desc, price_v, qty_v, success=f"“{name}” added to your catalogue.")
    if ok:
        st.rerun()


@st.dialog("Add product")
def _add_dialog():
    _form()


@st.dialog("Edit product")
def _edit_dialog(row):
    _form(row)


@st.dialog("Delete product?")
def _delete_dialog(row):
    st.write(f"**{row.name}** will be permanently removed. Any sale items that reference it are removed too.")
    a, b = st.columns(2)
    if b.button("Delete", type="primary", width="stretch", key="confirm_del_product"):
        ok, _ = feedback.run(Product.delete_product, int(row.id), success=f"“{row.name}” deleted.")
        if ok:
            st.rerun()
    if a.button("Cancel", width="stretch", key="cancel_del_product"):
        st.rerun()


def render() -> None:
    action = c.page_header("Products", "Manage your catalogue and stock levels.")
    if action.button("Add product", icon=":material/add:", type="primary", width="stretch", key="add_product"):
        _add_dialog()
    bundle = data.load()
    if bundle is None:
        return c.empty_state("Database not initialised", "Open the Dashboard and click “Initialise database”.", "database")
    df, q = bundle["products"], (st.session_state.get("global_q") or "").strip().lower()

    f1, f2, f3 = st.columns([2, 2, 1])
    status = f1.selectbox("Stock filter", ["All stock levels", "In stock", "Low stock", "Out of stock"], label_visibility="collapsed")
    sort = f2.selectbox("Sort", ["Newest first", "Name A–Z", "Price: high to low", "Price: low to high", "Stock: low to high"], label_visibility="collapsed")
    size = f3.selectbox("Rows", [10, 25, 50], label_visibility="collapsed", format_func=lambda n: f"{n} / page")

    if q:
        hay = df["name"].fillna("") + " " + df["description"] + " " + df["id"].astype(str)
        df = df[hay.str.lower().str.contains(q, regex=False)]
    qty = df["quantity"]
    df = df[{"All stock levels": qty >= 0, "In stock": qty > data.LOW_STOCK, "Low stock": (qty > 0) & (qty <= data.LOW_STOCK), "Out of stock": qty <= 0}[status]]
    col, asc = {"Newest first": ("id", False), "Name A–Z": ("name", True), "Price: high to low": ("price", False),
                "Price: low to high": ("price", True), "Stock: low to high": ("quantity", True)}[sort]
    df = df.sort_values(col, ascending=asc, key=(lambda s: s.fillna("").str.lower()) if col == "name" else None)

    if df.empty:
        return c.empty_state("No products found", "Try a different search or filter, or add a new product." if (q or status != "All stock levels") else "Add your first product to start billing.", "products")
    start, end = c.paginate(len(df), "products_page", size, (q, status, sort, size))
    page = df.iloc[start:end]
    tables.products(page)

    with st.container(key="manage"):
        pick, edit, delete = st.columns([4, 1, 1], vertical_alignment="center")
        chosen = pick.selectbox("Select product", page["id"].tolist(), index=None, placeholder="Select a product to edit or delete…",
                                format_func=lambda i: f"#{i} · {page.loc[page['id'] == i, 'name'].iloc[0]}", label_visibility="collapsed", key="product_pick")
        row = next(page[page["id"] == chosen].itertuples(), None) if chosen else None
        if edit.button("Edit", icon=":material/edit:", disabled=row is None, width="stretch", key="edit_product"):
            _edit_dialog(row)
        if delete.button("Delete", icon=":material/delete:", disabled=row is None, width="stretch", key="delete_product"):
            _delete_dialog(row)
