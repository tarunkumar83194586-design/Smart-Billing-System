"""Table row builders shared by the pages and the dashboard."""
from . import components as c
from .data import LOW_STOCK


def stock_badge(qty: int) -> str:
    if qty <= 0:
        return c.badge("Out of stock", "danger")
    return c.badge("Low stock", "warning") if qty <= LOW_STOCK else c.badge("In stock", "success")


def products(df) -> None:
    rows = [[f'<span class="sb-muted">#{r.id}</span>',
             f'<div class="sb-cell-title">{c.esc(r.name or "—")}</div><div class="sb-cell-sub">{c.esc(r.description)}</div>',
             c.money(r.price), f'{r.quantity:,}', stock_badge(r.quantity), c.money(r.price * r.quantity)] for r in df.itertuples()]
    c.table([("ID", ""), ("Product", ""), ("Price", "r num"), ("Qty", "r num"), ("Status", ""), ("Stock value", "r num")], rows)


def customers(df, stats) -> None:
    rows = []
    for r in df.itertuples():
        orders, spent = int(stats.loc[r.id, "orders"]), stats.loc[r.id, "spent"]
        rows.append([f'<span class="sb-muted">#{r.id}</span>',
                     f'<div class="sb-cell">{c.avatar(r.name)}<div><div class="sb-cell-title">{c.esc(r.name)}</div></div></div>',
                     c.esc(r.contact), f"{orders}", c.money(spent), c.badge("Active", "success") if orders else c.badge("New", "info")])
    c.table([("ID", ""), ("Customer", ""), ("Contact", ""), ("Orders", "r num"), ("Total spent", "r num"), ("Status", "")], rows)


def sales(df, names: dict) -> None:
    rows = []
    for r in df.itertuples():
        who = names.get(r.customer_id, f"Customer #{r.customer_id}")
        rows.append([f'<b>INV-{r.id:04d}</b>', f'<div class="sb-cell">{c.avatar(who, 32)}<span>{c.esc(who)}</span></div>',
                     r.date.strftime("%d %b %Y"), c.money(r.total_amount), c.badge("Completed", "success")])
    c.table([("Invoice", ""), ("Customer", ""), ("Date", ""), ("Amount", "r num"), ("Status", "")], rows)
