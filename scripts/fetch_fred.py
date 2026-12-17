#!/usr/bin/env python3
"""
Fetch economic data from FRED (Federal Reserve Economic Data)
Free API key at: https://fred.stlouisfed.org/docs/api/api_key.html
"""

import os
import requests
import pandas as pd
from pathlib import Path
from tqdm import tqdm
import argparse
from dotenv import load_dotenv

load_dotenv()

FRED_API_KEY = os.getenv("FRED_API_KEY")
BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

# Core US finance series for animated videos
SERIES = {
    # Inflation & Prices
    "CPIAUCSL": "cpi_all_items",           # CPI All Items
    "CPILFESL": "cpi_core",                # Core CPI (ex food/energy)
    "PCEPI": "pce_price_index",            # PCE Price Index
    "PCPI": "pce_core",                    # Core PCE

    # Employment
    "UNRATE": "unemployment_rate",         # Unemployment Rate
    "PAYEMS": "nonfarm_payrolls",          # Nonfarm Payrolls
    "CIVPART": "labor_force_participation",# Labor Force Participation
    "EMRATIO": "employment_population",    # Employment-Population Ratio
    "ICSA": "initial_claims",              # Initial Jobless Claims

    # Interest Rates
    "FEDFUNDS": "fed_funds_rate",          # Effective Federal Funds Rate
    "DGS10": "treasury_10y",               # 10-Year Treasury
    "DGS2": "treasury_2y",                 # 2-Year Treasury
    "DGS30": "treasury_30y",               # 30-Year Treasury
    "T10Y2Y": "yield_curve_10y2y",        # 10Y-2Y Spread
    "T10Y3M": "yield_curve_10y3m",        # 10Y-3M Spread

    # Money & Credit
    "M2SL": "m2_money_supply",             # M2 Money Supply
    "WALCL": "fed_balance_sheet",          # Fed Total Assets
    "TOTBKCR": "bank_credit",              # Total Bank Credit
    "CONSUMER": "consumer_credit",         # Consumer Credit

    # Housing
    "CSUSHPINSA": "case_shiller_national", # Case-Shiller Home Price Index
    "HOUST": "housing_starts",             # Housing Starts
    "PERMIT": "building_permits",          # Building Permits
    "MSACSR": "mortgage_rates_30y",        # 30-Year Mortgage Rate

    # Growth & Output
    "GDP": "gdp",                          # Gross Domestic Product
    "GDPC1": "real_gdp",                   # Real GDP
    "INDPRO": "industrial_production",     # Industrial Production
    "TCU": "capacity_utilization",         # Capacity Utilization

    # Trade & Dollar
    "DTWEXBGS": "dollar_index",            # Trade Weighted Dollar Index
    "BOPGSTB": "trade_balance",            # Trade Balance

    # Market Stress
    "VIXCLS": "vix",                       # VIX (via FRED)
    "BAMLH0A0HYM2": "high_yield_spread",   # ICE BofA High Yield Spread
    "BAMLC0A0CM": "investment_grade_spread",# ICE BofA IG Spread
}

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def fetch_series(series_id: str, filename: str) -> pd.DataFrame:
    """Fetch a single series from FRED."""
    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "observation_start": "1950-01-01",
        "sort_order": "asc",
    }

    response = requests.get(BASE_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    if "observations" not in data:
        raise ValueError(f"No observations for {series_id}: {data}")

    df = pd.DataFrame(data["observations"])
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])
    df = df[["date", "value"]].rename(columns={"value": filename})
    df = df.set_index("date")

    return df


def fetch_all() -> dict[str, pd.DataFrame]:
    """Fetch all series and return as dict of DataFrames."""
    results = {}

    for series_id, filename in tqdm(SERIES.items(), desc="Fetching FRED data"):
        try:
            df = fetch_series(series_id, filename)
            results[filename] = df
            # Save individual CSV
            df.to_csv(DATA_DIR / f"{filename}.csv")
        except Exception as e:
            print(f"Failed to fetch {series_id} ({filename}): {e}")

    return results


def fetch_specific(series_ids: list[str]) -> dict[str, pd.DataFrame]:
    """Fetch specific series by ID."""
    results = {}
    for series_id in series_ids:
        if series_id not in SERIES:
            print(f"Unknown series: {series_id}")
            continue
        filename = SERIES[series_id]
        try:
            df = fetch_series(series_id, filename)
            results[filename] = df
            df.to_csv(DATA_DIR / f"{filename}.csv")
        except Exception as e:
            print(f"Failed to fetch {series_id}: {e}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Fetch FRED economic data")
    parser.add_argument("--all", action="store_true", help="Fetch all series")
    parser.add_argument("--series", nargs="+", help="Specific series IDs to fetch")
    parser.add_argument("--list", action="store_true", help="List available series")
    args = parser.parse_args()

    if not FRED_API_KEY:
        print("ERROR: FRED_API_KEY not set in environment or .env file")
        print("Get free key at: https://fred.stlouisfed.org/docs/api/api_key.html")
        return 1

    if args.list:
        print("Available series:")
        for sid, name in SERIES.items():
            print(f"  {sid:20s} -> {name}")
        return 0

    if args.series:
        fetch_specific(args.series)
    else:
        fetch_all()

    print(f"\nData saved to {DATA_DIR}")
    return 0


if __name__ == "__main__":
    exit(main())