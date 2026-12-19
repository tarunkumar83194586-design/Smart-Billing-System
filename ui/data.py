"""Read-side data access. Every write goes through the existing backend classes untouched.

`load()` uses the backend's get_all/view_all methods. The two extra SELECTs (`top_products`, `sale_items`)
are read-only because the backend exposes no multi-row top-products query or sale-item reader.
"""
import calendar
from datetime import date, timedelta

import pandas as pd
import streamlit as st
from Database import conn

from customers import Customers
from products import Product
from sales import Sales
from salesIteam import SaleItems

LOW_STOCK = 10


@st.cache_data(ttl=30, show_spinner=False)
def load():
    """Return {'customers','products','sales'} DataFrames, or None when the tables don't exist yet."""
    try:
        rows = (Customers.get_all_customers(), Product.view_All_products(), Sales.view_All_sales())
    except Exception:  # noqa: BLE001
        _rollback()
        return None
    customers = pd.DataFrame(rows[0], columns=["id", "name", "contact"])
    products = pd.DataFrame(rows[1], columns=["id", "name", "description", "price", "quantity"])
    sales = pd.DataFrame(rows[2], columns=["id", "customer_id", "date", "total_amount"])
    products["price"] = products["price"].astype(float)
    sales["total_amount"] = sales["total_amount"].astype(float)
    sales["date"] = pd.to_datetime(sales["date"])
    return {
        "customers": customers.sort_values("id").reset_index(drop=True),
        "products": products.sort_values("id").reset_index(drop=True),
        "sales": sales.sort_values("id", ascending=False).reset_index(drop=True),
    }


def initialize_tables():
    """Same four CREATE TABLE calls as the CLI menus, in dependency order."""
    Customers.create_table()
    Product.create_table()
    Sales.create_table()
    SaleItems.create_table()


@st.cache_data(ttl=30, show_spinner=False)
def sales_total(start: date, end: date) -> float:
    try:
        value = Sales.total_Sales_by_date(start, end)
    except Exception:  # noqa: BLE001
        _rollback()
        return 0.0
    return float(value[0] or 0) if value else 0.0


def kpis(bundle: dict) -> dict:
    today = date.today()
    first = today.replace(day=1)
    last = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    prev_last = first - timedelta(days=1)
    month, prev = sales_total(first, last), sales_total(prev_last.replace(day=1), prev_last)
    sales = bundle["sales"]
    return {
        "revenue": float(sales["total_amount"].sum()),
        "orders": len(sales),
        "products": len(bundle["products"]),
        "customers": len(bundle["customers"]),
        "today": sales_total(today, today),
        "month": month,
        "month_delta": ((month - prev) / prev * 100) if prev else None,
    }


@st.cache_data(ttl=30, show_spinner=False)
def top_products(limit: int = 5) -> pd.DataFrame:
    sql = """SELECT p.name, SUM(si.quantity) AS units FROM sale_items si
             JOIN products p ON p.id = si.product_id GROUP BY p.name ORDER BY units DESC LIMIT %s"""
    return _query(sql, (limit,), ["name", "units"])


@st.cache_data(ttl=30, show_spinner=False)
def sale_items(sale_id: int) -> pd.DataFrame:
    sql = """SELECT p.name, si.quantity, si.price FROM sale_items si
             JOIN products p ON p.id = si.product_id WHERE si.sale_id = %s ORDER BY si.id"""
    df = _query(sql, (sale_id,), ["name", "quantity", "price"])
    df["price"] = df["price"].astype(float)
    return df


def customer_stats(bundle: dict) -> pd.DataFrame:
    grouped = bundle["sales"].groupby("customer_id")["total_amount"].agg(orders="count", spent="sum")
    return grouped.reindex(bundle["customers"]["id"]).fillna(0)


def _query(sql, params, columns) -> pd.DataFrame:
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
    except Exception:  # noqa: BLE001
        _rollback()
        rows = []
    return pd.DataFrame(rows, columns=columns)


def _rollback() -> None:
    try:
        conn.rollback()
    except Exception:  # noqa: BLE001
        pass
