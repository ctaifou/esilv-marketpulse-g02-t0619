"""Checkpoint B (TD07-TD08): real Yahoo Finance fetch, then instrument vs benchmark.

Usage (from the repository root):
    python scripts/checkpoint_b_yahoo.py data       -> capture 03_yahoo_market_data.png
    python scripts/checkpoint_b_yahoo.py benchmark  -> capture 04_instrument_benchmark.png
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import (
    align_series,
    calculate_period_return,
    calculate_relative_performance,
)
from src.providers.yahoo_provider import fetch_prices_for_ticker

EXPECTED_KEYS = {"date", "ticker", "open", "high", "low", "close", "volume"}
PERIOD = "1mo"
INTERVAL = "1d"


def check_canonical(rows):
    for row in rows:
        assert set(row) == EXPECTED_KEYS, f"Unexpected keys: {sorted(row)}"
        assert isinstance(row["date"], str) and isinstance(row["ticker"], str)
        for key in ("open", "high", "low", "close"):
            assert isinstance(row[key], float)
        assert isinstance(row["volume"], int)


def show_data():
    for ticker in ("AAPL", "SP500"):
        rows = fetch_prices_for_ticker(ticker, period=PERIOD, interval=INTERVAL)
        check_canonical(rows)
        print(f"{ticker}: {len(rows)} observations (period={PERIOD}, interval={INTERVAL})")
        print("  first:", rows[0])
        print("  last :", rows[-1])
    print("Canonical format OK (date, ticker, open, high, low, close, volume)")

    try:
        fetch_prices_for_ticker("UNKNOWN")
    except ValueError as error:
        print("UNKNOWN -> ValueError:", error)
    else:
        raise AssertionError("ValueError expected for UNKNOWN")


def show_benchmark():
    apple = fetch_prices_for_ticker("AAPL", period=PERIOD, interval=INTERVAL)
    sp500 = fetch_prices_for_ticker("SP500", period=PERIOD, interval=INTERVAL)

    for ticker, rows in (("AAPL", apple), ("SP500", sp500)):
        print(f"{ticker:6} | period={PERIOD} | interval={INTERVAL} | {len(rows)} obs | "
              f"{rows[0]['date']} -> {rows[-1]['date']} | "
              f"close {rows[0]['close']:.2f} -> {rows[-1]['close']:.2f}")

    same = [r["date"] for r in apple] == [r["date"] for r in sp500]
    print("Same dates for both series:", same)

    aligned_apple, aligned_sp500 = align_series(apple, sp500)
    apple_return = calculate_period_return(aligned_apple)
    sp500_return = calculate_period_return(aligned_sp500)
    relative = calculate_relative_performance(apple_return, sp500_return)
    print(f"Common dates: {len(aligned_apple)}")
    print(f"AAPL return : {apple_return:+.2f} %")
    print(f"SP500 return: {sp500_return:+.2f} %")
    print(f"Relative performance AAPL vs SP500: {relative:+.2f} points")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "data"
    print(f"Run at {datetime.now():%Y-%m-%d %H:%M:%S}")
    if mode == "data":
        show_data()
    elif mode == "benchmark":
        show_benchmark()
    else:
        sys.exit("Usage: python scripts/checkpoint_b_yahoo.py [data|benchmark]")
