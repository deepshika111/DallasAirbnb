from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "zillow_public" / "clean" / "dallas_market_monthly.csv"
SUMMARY_PATH = ROOT / "data" / "zillow_public" / "clean" / "summary_metrics.json"


st.set_page_config(
    page_title="Dallas Zillow Market Dashboard",
    page_icon="🏙️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #0b1f3a 0%, #10294d 100%);
    }
    .hero {
        padding: 1.2rem 1.4rem;
        border-radius: 22px;
        background: linear-gradient(135deg, #173a46 0%, #295a63 52%, #4d7a62 100%);
        color: #f7f2e9;
        box-shadow: 0 20px 45px rgba(23, 58, 70, 0.18);
        margin-bottom: 1rem;
    }
    .hero h1 {
        margin: 0;
        font-size: 2rem;
        letter-spacing: 0.01em;
    }
    .hero p {
        margin: 0.45rem 0 0 0;
        max-width: 56rem;
        line-height: 1.5;
        opacity: 0.94;
    }
    .badge {
        display: inline-block;
        margin-top: 0.85rem;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        background: rgba(255, 248, 235, 0.12);
        font-size: 0.85rem;
    }
    .section-card {
        border-radius: 18px;
        padding: 0.9rem 1rem 0.6rem;
        background: rgba(255, 255, 255, 0.62);
        border: 1px solid rgba(23, 58, 70, 0.08);
        box-shadow: 0 10px 24px rgba(27, 41, 48, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_market_data() -> tuple[pd.DataFrame, dict[str, object]]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Could not find {DATA_PATH}. Run `python scripts/build_zillow_public_project.py` first."
        )
    if not SUMMARY_PATH.exists():
        raise FileNotFoundError(
            f"Could not find {SUMMARY_PATH}. Run `python scripts/build_zillow_public_project.py` first."
        )

    market = pd.read_csv(DATA_PATH, parse_dates=["date"])
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    market = market.sort_values("date").reset_index(drop=True)
    return market, summary


def fmt_money(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"${value:,.0f}"


def fmt_number(value: float | int | None, decimals: int = 1) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.{decimals}f}"


def fmt_pct(value: float | int | None, decimals: int = 2) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.{decimals}f}%"


def latest_delta(frame: pd.DataFrame, column: str) -> float | None:
    series = frame[column].dropna()
    if len(series) < 2:
        return None
    return float(series.iloc[-1] - series.iloc[-2])


def latest_value(frame: pd.DataFrame, column: str) -> float | None:
    series = frame[column].dropna()
    if series.empty:
        return None
    return float(series.iloc[-1])


market, summary = load_market_data()

st.markdown(
    f"""
    <div class="hero">
        <h1>Dallas Zillow Monthly Market Dashboard</h1>
        <p>
            Official Zillow Research metro data for Dallas, Texas. This dashboard tracks rent,
            home values, inventory, and sales momentum using Zillow's public monthly releases.
        </p>
        <div class="badge">Latest month: {summary.get("latest_month", "N/A")} | Source: Zillow Research public data</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Controls")
    st.caption("Use the filters below to inspect a time window or focus on specific market signals.")

    min_date = market["date"].min().date()
    max_date = market["date"].max().date()
    date_window = st.slider(
        "Date range",
        min_value=min_date,
        max_value=max_date,
        value=(max_date.replace(year=max_date.year - 5) if max_date.year - min_date.year >= 5 else min_date, max_date),
        format="YYYY-MM",
    )

    metric_options = {
        "Rent Index (ZORI)": "zori",
        "Home Value Index (ZHVI)": "zhvi",
        "Inventory": "inventory",
        "Sales Count Nowcast": "sales_count_now",
        "Annual Rent-to-Value %": "annual_rent_to_value_pct",
    }
    selected_metric = st.selectbox("Primary metric", list(metric_options.keys()), index=0)
    show_growth_rates = st.toggle("Show YoY growth panel", value=True)
    show_data_table = st.toggle("Show filtered data table", value=False)

filtered = market.loc[
    (market["date"].dt.date >= date_window[0]) & (market["date"].dt.date <= date_window[1])
].copy()

metric_cols = st.columns(4)
metric_cols[0].metric("ZORI", fmt_money(latest_value(filtered, "zori")), delta=fmt_number(latest_delta(filtered, "zori"), 1))
metric_cols[1].metric("ZHVI", fmt_money(latest_value(filtered, "zhvi")), delta=fmt_number(latest_delta(filtered, "zhvi"), 1))
metric_cols[2].metric("Inventory", fmt_number(latest_value(filtered, "inventory"), 0), delta=fmt_number(latest_delta(filtered, "inventory"), 0))
metric_cols[3].metric("Sales Count", fmt_number(latest_value(filtered, "sales_count_now"), 0), delta=fmt_number(latest_delta(filtered, "sales_count_now"), 0))

left_col, right_col = st.columns([1.25, 0.95])

with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Primary Trend")
    primary_column = metric_options[selected_metric]
    trend_frame = filtered[["date", primary_column]].dropna().set_index("date")
    st.line_chart(trend_frame, height=360, color=["#295a63"])
    st.caption(f"Viewing `{primary_column}` from {date_window[0]} to {date_window[1]}.")
    st.markdown("</div>", unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Latest Snapshot")
    st.write(
        {
            "Metro": summary.get("metro"),
            "Latest month": summary.get("latest_month"),
            "ZORI": fmt_money(summary.get("zori")),
            "ZHVI": fmt_money(summary.get("zhvi")),
            "Inventory": fmt_number(summary.get("inventory"), 0),
            "Sales count nowcast": fmt_number(summary.get("sales_count_now"), 0),
            "Annual rent-to-value ratio": fmt_pct(summary.get("annual_rent_to_value_pct"), 3),
            "ZORI YoY": fmt_pct(summary.get("zori_yoy_pct"), 3),
            "ZHVI YoY": fmt_pct(summary.get("zhvi_yoy_pct"), 3),
        }
    )
    st.markdown("</div>", unsafe_allow_html=True)

index_source = filtered[["date", "zori", "zhvi"]].dropna().copy()
if not index_source.empty:
    index_source["zori_indexed"] = index_source["zori"] / index_source["zori"].iloc[0] * 100
    index_source["zhvi_indexed"] = index_source["zhvi"] / index_source["zhvi"].iloc[0] * 100

compare_col, ratio_col = st.columns([1.05, 1.15])

with compare_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Rent vs Value Growth")
    if index_source.empty:
        st.info("Not enough overlapping rent and home-value data in the selected window.")
    else:
        st.line_chart(
            index_source.set_index("date")[["zori_indexed", "zhvi_indexed"]],
            height=300,
            color=["#b56f1f", "#3c7a5c"],
        )
    st.markdown("</div>", unsafe_allow_html=True)

with ratio_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Market Efficiency View")
    ratio_frame = filtered[["date", "annual_rent_to_value_pct"]].dropna().set_index("date")
    if ratio_frame.empty:
        st.info("Rent-to-value ratio is not available for this filtered window.")
    else:
        st.area_chart(ratio_frame, height=300, color=["#8f3b2f"])
    st.markdown("</div>", unsafe_allow_html=True)

if show_growth_rates:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("YoY Growth Panel")
    yoy_columns = [
        column
        for column in ["zori_yoy_pct", "zhvi_yoy_pct", "inventory_yoy_pct", "sales_count_yoy_pct"]
        if column in filtered.columns
    ]
    yoy_frame = filtered[["date", *yoy_columns]].dropna(how="all", subset=yoy_columns)
    if yoy_frame.empty:
        st.info("YoY growth rates are not available in the selected range.")
    else:
        st.line_chart(yoy_frame.set_index("date"), height=280)
    st.markdown("</div>", unsafe_allow_html=True)

if show_data_table:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Filtered Market Table")
    display_frame = filtered.copy()
    display_frame["date"] = display_frame["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(display_frame, use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered CSV",
        data=display_frame.to_csv(index=False).encode("utf-8"),
        file_name="dallas_zillow_filtered.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.caption(
    "Run `python scripts/build_zillow_public_project.py` to refresh the official Zillow monthly files, "
    "then relaunch this dashboard."
)
