#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str((Path(__file__).resolve().parents[1] / ".mplconfig")))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import requests
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, PatternFill


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "zillow_public" / "raw"
CLEAN_DIR = ROOT / "data" / "zillow_public" / "clean"
FIGURES_DIR = ROOT / "figures" / "zillow_public"
SQLITE_PATH = ROOT / "zillow_dallas_market.db"
EXCEL_PATH = ROOT / "excel" / "zillow_dallas_market_report.xlsx"
SUMMARY_PATH = CLEAN_DIR / "summary_metrics.json"

TARGET_METRO_HINTS = [
    "Dallas-Fort Worth-Arlington, TX",
    "Dallas-Fort Worth, TX",
    "Dallas, TX",
]

DATASETS = {
    "zori": {
        "url": "https://files.zillowstatic.com/research/public_csvs/zori/Metro_zori_uc_sfrcondomfr_sm_month.csv",
        "label": "Zillow Observed Rent Index",
        "value_column": "zori",
    },
    "zhvi": {
        "url": "https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv",
        "label": "Zillow Home Value Index",
        "value_column": "zhvi",
    },
    "sales_count_now": {
        "url": "https://files.zillowstatic.com/research/public_csvs/sales_count_now/Metro_sales_count_now_uc_sfrcondo_month.csv",
        "label": "Sales Count Nowcast",
        "value_column": "sales_count_now",
    },
    "inventory": {
        "url": "https://files.zillowstatic.com/research/public_csvs/invt_fs/Metro_invt_fs_uc_sfrcondo_sm_month.csv",
        "label": "For-Sale Inventory",
        "value_column": "inventory",
    },
}

ID_COLUMNS = ["RegionID", "SizeRank", "RegionName", "RegionType", "StateName"]


def ensure_directories() -> None:
    for directory in [RAW_DIR, CLEAN_DIR, FIGURES_DIR, EXCEL_PATH.parent]:
        directory.mkdir(parents=True, exist_ok=True)


def download_file(url: str, target_path: Path) -> None:
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    target_path.write_bytes(response.content)


def load_raw_dataset(name: str, url: str) -> pd.DataFrame:
    target_path = RAW_DIR / f"{name}.csv"
    download_file(url, target_path)
    return pd.read_csv(target_path)


def choose_dallas_metro(frame: pd.DataFrame) -> pd.Series:
    working = frame.copy()
    if "RegionType" in working.columns:
        working = working.loc[
            working["RegionType"].astype(str).str.lower().isin(["metro", "msa"])
        ].copy()
    if "StateName" in working.columns:
        working = working.loc[working["StateName"].astype(str).str.upper() == "TX"].copy()

    if working.empty:
        raise RuntimeError("No Texas metro rows found in the Zillow dataset.")

    working["match_score"] = 0
    region_names = working["RegionName"].fillna("").astype(str)
    for rank, hint in enumerate(TARGET_METRO_HINTS[::-1], start=1):
        working.loc[region_names.str.contains(hint, case=False, regex=False), "match_score"] += rank * 10
    working.loc[region_names.str.contains("Dallas", case=False, regex=False), "match_score"] += 5
    working = working.sort_values(["match_score", "SizeRank"], ascending=[False, True])

    if int(working.iloc[0]["match_score"]) == 0:
        candidates = working["RegionName"].head(10).tolist()
        raise RuntimeError(
            "Could not confidently identify the Dallas metro row. Top Texas metro candidates: "
            + ", ".join(candidates)
        )
    return working.iloc[0]


def reshape_monthly_series(frame: pd.DataFrame, value_column: str, dataset_name: str) -> tuple[pd.DataFrame, dict[str, object]]:
    metro_row = choose_dallas_metro(frame)
    id_payload = {column: metro_row[column] for column in ID_COLUMNS if column in metro_row.index}
    month_columns = [column for column in frame.columns if column not in ID_COLUMNS]
    month_columns = [column for column in month_columns if str(column)[:4].isdigit()]

    long_frame = pd.DataFrame(
        {
            "date": pd.to_datetime(month_columns, errors="coerce"),
            value_column: pd.to_numeric([metro_row[column] for column in month_columns], errors="coerce"),
        }
    ).dropna(subset=["date"])
    long_frame["dataset"] = dataset_name

    metadata = {
        "dataset": dataset_name,
        "value_column": value_column,
        "region_name": id_payload.get("RegionName"),
        "region_type": id_payload.get("RegionType"),
        "state_name": id_payload.get("StateName"),
        "region_id": id_payload.get("RegionID"),
        "size_rank": id_payload.get("SizeRank"),
    }
    return long_frame.sort_values("date").reset_index(drop=True), metadata


def build_market_table(dataset_frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    merged: pd.DataFrame | None = None
    for frame in dataset_frames.values():
        value_columns = [column for column in frame.columns if column not in {"date", "dataset"}]
        subset = frame[["date", *value_columns]].copy()
        merged = subset if merged is None else merged.merge(subset, on="date", how="outer")

    assert merged is not None
    merged = merged.sort_values("date").reset_index(drop=True)
    if {"zori", "zhvi"}.issubset(merged.columns):
        merged["annual_rent_to_value_pct"] = ((merged["zori"] * 12) / merged["zhvi"] * 100).round(3)
        merged["zori_yoy_pct"] = merged["zori"].pct_change(12, fill_method=None).mul(100).round(3)
        merged["zhvi_yoy_pct"] = merged["zhvi"].pct_change(12, fill_method=None).mul(100).round(3)
    if "inventory" in merged.columns:
        merged["inventory_yoy_pct"] = merged["inventory"].pct_change(12, fill_method=None).mul(100).round(3)
    if "sales_count_now" in merged.columns:
        merged["sales_count_yoy_pct"] = merged["sales_count_now"].pct_change(12, fill_method=None).mul(100).round(3)
    return merged


def save_figures(market_table: pd.DataFrame) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    if "zori" in market_table.columns:
        plt.figure(figsize=(11, 6))
        plt.plot(market_table["date"], market_table["zori"], color="#1f77b4", linewidth=2.2)
        plt.title("Dallas Metro Zillow Observed Rent Index (ZORI)")
        plt.xlabel("Month")
        plt.ylabel("Rent Index ($)")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "dallas_zori_trend.png", dpi=200)
        plt.close()

    if "zhvi" in market_table.columns:
        plt.figure(figsize=(11, 6))
        plt.plot(market_table["date"], market_table["zhvi"], color="#2ca02c", linewidth=2.2)
        plt.title("Dallas Metro Zillow Home Value Index (ZHVI)")
        plt.xlabel("Month")
        plt.ylabel("Home Value Index ($)")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "dallas_zhvi_trend.png", dpi=200)
        plt.close()

    if {"zori", "zhvi"}.issubset(market_table.columns):
        base = market_table.dropna(subset=["zori", "zhvi"]).copy()
        if not base.empty:
            base["zori_indexed"] = base["zori"] / base["zori"].iloc[0] * 100
            base["zhvi_indexed"] = base["zhvi"] / base["zhvi"].iloc[0] * 100
            plt.figure(figsize=(11, 6))
            plt.plot(base["date"], base["zori_indexed"], label="ZORI Indexed to 100", linewidth=2)
            plt.plot(base["date"], base["zhvi_indexed"], label="ZHVI Indexed to 100", linewidth=2)
            plt.title("Dallas Metro Rent vs Home Value Growth")
            plt.xlabel("Month")
            plt.ylabel("Indexed Growth")
            plt.legend()
            plt.tight_layout()
            plt.savefig(FIGURES_DIR / "dallas_rent_vs_value_growth.png", dpi=200)
            plt.close()

    if "annual_rent_to_value_pct" in market_table.columns:
        plt.figure(figsize=(11, 6))
        plt.plot(market_table["date"], market_table["annual_rent_to_value_pct"], color="#d62728", linewidth=2.2)
        plt.title("Dallas Metro Annualized Rent-to-Value Ratio")
        plt.xlabel("Month")
        plt.ylabel("Annual Rent / Home Value (%)")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "dallas_rent_to_value_ratio.png", dpi=200)
        plt.close()

    if "inventory" in market_table.columns:
        plt.figure(figsize=(11, 6))
        plt.plot(market_table["date"], market_table["inventory"], color="#9467bd", linewidth=2.2)
        plt.title("Dallas Metro For-Sale Inventory")
        plt.xlabel("Month")
        plt.ylabel("Inventory")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "dallas_inventory_trend.png", dpi=200)
        plt.close()


def write_sqlite(market_table: pd.DataFrame, metadata: pd.DataFrame) -> None:
    with sqlite3.connect(SQLITE_PATH) as connection:
        market_table.to_sql("dallas_market_monthly", connection, if_exists="replace", index=False)
        metadata.to_sql("dataset_metadata", connection, if_exists="replace", index=False)


def write_excel(market_table: pd.DataFrame, summary: dict[str, object]) -> None:
    workbook = Workbook()
    summary_sheet = workbook.active
    summary_sheet.title = "Summary"
    summary_sheet["A1"] = "Dallas Zillow Public Market Summary"
    summary_sheet["A1"].font = Font(size=15, bold=True)
    summary_sheet["A3"] = "Metric"
    summary_sheet["B3"] = "Value"
    summary_sheet["A3"].font = summary_sheet["B3"].font = Font(bold=True)
    summary_sheet["A3"].fill = summary_sheet["B3"].fill = PatternFill(fill_type="solid", fgColor="D9EAD3")

    row_number = 4
    for key, value in summary.items():
        summary_sheet[f"A{row_number}"] = key
        summary_sheet[f"B{row_number}"] = value
        row_number += 1

    market_sheet = workbook.create_sheet("Monthly Market Data")
    market_sheet.append(list(market_table.columns))
    for row in market_table.itertuples(index=False, name=None):
        market_sheet.append(list(row))

    chart = LineChart()
    chart.title = "Dallas ZORI vs ZHVI"
    chart.y_axis.title = "Value"
    chart.x_axis.title = "Month"
    if {"zori", "zhvi"}.issubset(market_table.columns):
        min_col = market_table.columns.get_loc("zori") + 1
        max_col = market_table.columns.get_loc("zhvi") + 1
        data = Reference(market_sheet, min_col=min_col + 1, max_col=max_col + 1, min_row=1, max_row=len(market_table) + 1)
        categories = Reference(market_sheet, min_col=1, min_row=2, max_row=len(market_table) + 1)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(categories)
        chart.height = 8
        chart.width = 15
        summary_sheet.add_chart(chart, "D3")

    workbook.save(EXCEL_PATH)


def build_summary(market_table: pd.DataFrame, metadata_rows: list[dict[str, object]]) -> dict[str, object]:
    latest = market_table.dropna(how="all", subset=[column for column in market_table.columns if column != "date"]).iloc[-1]
    summary = {
        "source": "Zillow Research public housing data",
        "update_cadence": "Monthly (published on the 16th, per Zillow Research)",
        "metro": metadata_rows[0]["region_name"] if metadata_rows else "Dallas metro",
        "latest_month": latest["date"].strftime("%Y-%m-%d"),
    }
    for column in ["zori", "zhvi", "inventory", "sales_count_now", "annual_rent_to_value_pct", "zori_yoy_pct", "zhvi_yoy_pct"]:
        if column in market_table.columns:
            value = latest.get(column)
            summary[column] = None if pd.isna(value) else round(float(value), 3)
    return summary


def main() -> None:
    ensure_directories()

    dataset_frames: dict[str, pd.DataFrame] = {}
    metadata_rows: list[dict[str, object]] = []

    for dataset_name, config in DATASETS.items():
        raw_frame = load_raw_dataset(dataset_name, config["url"])
        long_frame, metadata = reshape_monthly_series(raw_frame, config["value_column"], dataset_name)
        dataset_frames[dataset_name] = long_frame
        metadata_rows.append(metadata | {"url": config["url"], "label": config["label"]})
        long_frame.to_csv(CLEAN_DIR / f"{dataset_name}_dallas_monthly.csv", index=False)

    market_table = build_market_table(dataset_frames)
    market_table.to_csv(CLEAN_DIR / "dallas_market_monthly.csv", index=False)

    metadata_frame = pd.DataFrame(metadata_rows)
    metadata_frame.to_csv(CLEAN_DIR / "dataset_metadata.csv", index=False)

    summary = build_summary(market_table, metadata_rows)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    save_figures(market_table)
    write_sqlite(market_table, metadata_frame)
    write_excel(market_table, summary)

    print("Zillow public monthly market build complete.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
