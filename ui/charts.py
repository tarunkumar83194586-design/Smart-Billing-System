"""Plotly figures. Colours come from the active theme so charts follow light/dark mode."""
import pandas as pd
import plotly.graph_objects as go

from . import theme
from .components import CURRENCY

PRIMARY, SECONDARY = "#2563EB", "#3B82F6"
CONFIG = {"displayModeBar": False}


def _style(fig: go.Figure, height: int = 290) -> go.Figure:
    t = theme.tokens()
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=8, b=4), showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", color=t["muted"], size=12),
        hoverlabel=dict(bgcolor=t["solid"], bordercolor=t["border"], font=dict(color=t["text"])),
        xaxis=dict(showgrid=False, zeroline=False, linecolor=t["border"]),
        yaxis=dict(gridcolor=t["grid"], zeroline=False, tickprefix=CURRENCY, automargin=True),
    )
    return fig


def monthly_sales(sales: pd.DataFrame, months: int = 6):
    if sales.empty:
        return None
    idx = pd.period_range(end=pd.Timestamp.today().to_period("M"), periods=months, freq="M")
    totals = sales.groupby(sales["date"].dt.to_period("M"))["total_amount"].sum().reindex(idx, fill_value=0)
    fig = go.Figure(go.Bar(x=[p.strftime("%b %Y") for p in idx], y=totals.values, marker=dict(color=PRIMARY),
                           hovertemplate=f"%{{x}}<br>{CURRENCY}%{{y:,.2f}}<extra></extra>"))
    try:
        fig.update_traces(marker_cornerradius=8)
    except ValueError:
        pass
    return _style(fig)


def revenue_trend(sales: pd.DataFrame, days: int = 30):
    if sales.empty:
        return None
    end = pd.Timestamp.today().normalize()
    idx = pd.date_range(end - pd.Timedelta(days=days - 1), end)
    daily = sales.groupby(sales["date"].dt.normalize())["total_amount"].sum().reindex(idx, fill_value=0)
    fig = go.Figure(go.Scatter(x=idx, y=daily.values, mode="lines", line=dict(color=PRIMARY, width=3, shape="spline"),
                               fill="tozeroy", fillcolor="rgba(37,99,235,.14)",
                               hovertemplate=f"%{{x|%d %b}}<br>{CURRENCY}%{{y:,.2f}}<extra></extra>"))
    return _style(fig)


def top_products(df: pd.DataFrame):
    if df.empty:
        return None
    df = df.sort_values("units")
    fig = go.Figure(go.Bar(x=df["units"], y=df["name"], orientation="h", marker=dict(color=SECONDARY),
                           hovertemplate="%{y}<br>%{x} units<extra></extra>"))
    try:
        fig.update_traces(marker_cornerradius=8)
    except ValueError:
        pass
    _style(fig)
    fig.update_layout(yaxis=dict(tickprefix="", showgrid=False, automargin=True), xaxis=dict(showgrid=True, gridcolor=theme.tokens()["grid"]))
    return fig


def customer_growth(sales: pd.DataFrame, months: int = 6):
    """The customers table has no created-at column, so growth is measured by each customer's first purchase."""
    if sales.empty:
        return None
    first = sales.groupby("customer_id")["date"].min().dt.to_period("M").value_counts().sort_index().cumsum()
    idx = pd.period_range(end=pd.Timestamp.today().to_period("M"), periods=months, freq="M")
    series = first.reindex(first.index.union(idx)).ffill().fillna(0).reindex(idx)
    fig = go.Figure(go.Scatter(x=[p.strftime("%b %Y") for p in idx], y=series.values, mode="lines+markers",
                               line=dict(color="#10B981", width=3, shape="spline"), marker=dict(size=8),
                               hovertemplate="%{x}<br>%{y:.0f} customers<extra></extra>"))
    _style(fig)
    fig.update_layout(yaxis=dict(tickprefix="", gridcolor=theme.tokens()["grid"], rangemode="tozero", dtick=1 if series.max() < 6 else None))
    return fig


def range_trend(sales: pd.DataFrame, start, end):
    """Daily sales between two dates (Reports page)."""
    idx = pd.date_range(pd.Timestamp(start), pd.Timestamp(end))
    if sales.empty or len(idx) == 0:
        return None
    daily = sales.groupby(sales["date"].dt.normalize())["total_amount"].sum().reindex(idx, fill_value=0)
    fig = go.Figure(go.Bar(x=idx, y=daily.values, marker=dict(color=PRIMARY), hovertemplate=f"%{{x|%d %b %Y}}<br>{CURRENCY}%{{y:,.2f}}<extra></extra>"))
    try:
        fig.update_traces(marker_cornerradius=6)
    except ValueError:
        pass
    return _style(fig)
