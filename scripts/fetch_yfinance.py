#!/usr/bin/env python3
"""
Fetch market data from Yahoo Finance (free, no API key needed)
"""

import os
import yfinance as yf
import pandas as pd
from pathlib import Path
from tqdm import tqdm
import argparse
import time
import ssl

# Bypass SSL certificate verification for environments with broken cert stores
ssl._create_default_https_context = ssl._create_unverified_context

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Core tickers for US finance videos
TICKERS = {
    # Indices
    "^GSPC": "sp500",           # S&P 500
    "^DJI": "dow_jones",        # Dow Jones
    "^IXIC": "nasdaq",          # Nasdaq Composite
    "^RUT": "russell_2000",     # Russell 2000
    "^VIX": "vix",              # VIX

    # Sector ETFs
    "XLF": "financials",        # Financial Select Sector
    "XLK": "technology",        # Technology Select Sector
    "XLE": "energy",            # Energy Select Sector
    "XLV": "healthcare",        # Health Care Select Sector
    "XLI": "industrials",       # Industrial Select Sector
    "XLP": "consumer_staples",  # Consumer Staples
    "XLY": "consumer_disc",     # Consumer Discretionary
    "XLU": "utilities",         # Utilities
    "XLB": "materials",         # Materials
    "XLRE": "real_estate",      # Real Estate
    "XLC": "communication",     # Communication Services

    # Factor ETFs
    "MTUM": "momentum",         # iShares Momentum Factor
    "QUAL": "quality",          # iShares Quality Factor
    "VLUE": "value",            # iShares Value Factor
    "SIZE": "size",             # iShares Size Factor
    "USMV": "min_vol",          # iShares Min Vol
    "SPHB": "high_beta",        # Invesco S&P 500 High Beta

    # Bonds & Rates
    "TLT": "long_treasury",     # iShares 20+ Year Treasury
    "IEF": "mid_treasury",      # iShares 7-10 Year Treasury
    "SHY": "short_treasury",    # iShares 1-3 Year Treasury
    "LQD": "investment_grade",  # iShares Investment Grade Corporate
    "HYG": "high_yield",        # iShares High Yield Corporate
    "TIP": "tips",              # iShares TIPS
    "MBB": "mortgage_backed",   # iShares MBS

    # Commodities & Currency
    "GLD": "gold",              # SPDR Gold Shares
    "SLV": "silver",            # iShares Silver Trust
    "USO": "oil",               # United States Oil Fund
    "UUP": "dollar_index",      # Invesco DB Dollar Index
    "BTC-USD": "bitcoin",       # Bitcoin

    # International
    "EFA": "developed_intl",    # iShares MSCI EAFE
    "EEM": "emerging_markets",  # iShares MSCI Emerging Markets
    "VEA": "developed_ex_us",   # Vanguard FTSE Developed Markets
    "VWO": "emerging_ex_china", # Vanguard FTSE Emerging Markets

    # Mega-cap stocks (for individual stock videos)
    "AAPL": "apple",
    "MSFT": "microsoft",
    "NVDA": "nvidia",
    "GOOGL": "google",
    "AMZN": "amazon",
    "META": "meta",
    "TSLA": "tesla",
    "BRK-B": "berkshire",
    "JPM": "jpmorgan",
    "V": "visa",
}


def fetch_ticker(symbol: str, filename: str, period: str = "max") -> pd.DataFrame:
    """Fetch historical data for a single ticker."""
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, auto_adjust=True)

    if df.empty:
        raise ValueError(f"No data for {symbol}")

    df = df[["Open", "High", "Low", "Close", "Volume"]]
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.columns = [f"{filename}_{col.lower()}" for col in df.columns]

    return df


def fetch_all(period: str = "max") -> dict[str, pd.DataFrame]:
    """Fetch all tickers."""
    results = {}

    for symbol, filename in tqdm(TICKERS.items(), desc="Fetching Yahoo Finance data"):
        try:
            df = fetch_ticker(symbol, filename, period)
            results[filename] = df
            df.to_csv(DATA_DIR / f"{filename}.csv")
        except Exception as e:
            print(f"Failed to fetch {symbol} ({filename}): {e}")
        time.sleep(0.1)  # Be nice to Yahoo

    return results


def fetch_specific(tickers: list[str], period: str = "max") -> dict[str, pd.DataFrame]:
    """Fetch specific tickers by symbol."""
    results = {}
    for symbol in tickers:
        if symbol not in TICKERS:
            print(f"Unknown ticker: {symbol}")
            continue
        filename = TICKERS[symbol]
        try:
            df = fetch_ticker(symbol, filename, period)
            results[filename] = df
            df.to_csv(DATA_DIR / f"{filename}.csv")
        except Exception as e:
            print(f"Failed to fetch {symbol}: {e}")
    return results


def fetch_returns_data(tickers: list[str], lookback_days: int = 252) -> pd.DataFrame:
    """Fetch and calculate returns for multiple tickers."""
    end = pd.Timestamp.now()
    start = end - pd.Timedelta(days=lookback_days * 2)  # Buffer for weekends

    data = {}
    for symbol in tickers:
        if symbol not in TICKERS:
            continue
        try:
            df = yf.Ticker(symbol).history(start=start, end=end, auto_adjust=True)
            if not df.empty:
                data[TICKERS[symbol]] = df["Close"]
        except Exception:
            pass

    if not data:
        return pd.DataFrame()

    prices = pd.DataFrame(data)
    returns = prices.pct_change().dropna()
    return returns


def main():
    parser = argparse.ArgumentParser(description="Fetch Yahoo Finance market data")
    parser.add_argument("--all", action="store_true", help="Fetch all tickers")
    parser.add_argument("--tickers", nargs="+", help="Specific tickers to fetch")
    parser.add_argument("--period", default="max", help="Period: 1d,5d,1mo,3mo,6mo,1y,2y,5y,10y,ytd,max")
    parser.add_argument("--returns", nargs="+", help="Calculate returns for tickers")
    parser.add_argument("--lookback", type=int, default=252, help="Lookback days for returns")
    parser.add_argument("--list", action="store_true", help="List available tickers")
    args = parser.parse_args()

    if args.list:
        print("Available tickers:")
        for sym, name in TICKERS.items():
            print(f"  {sym:12s} -> {name}")
        return 0

    if args.returns:
        returns = fetch_returns_data(args.returns, args.lookback)
        if not returns.empty:
            returns.to_csv(DATA_DIR / "returns_matrix.csv")
            print(f"Returns matrix saved: {returns.shape}")
        return 0

    if args.tickers:
        fetch_specific(args.tickers, args.period)
    else:
        fetch_all(args.period)

    print(f"\nData saved to {DATA_DIR}")
    return 0


if __name__ == "__main__":
    exit(main())