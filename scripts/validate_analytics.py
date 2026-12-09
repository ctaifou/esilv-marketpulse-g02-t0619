"""Validate src/analytics.py on small fictional series (no data loading)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
    index_by_date,
)


def make_series(ticker, closes, dates):
    return [{"date": d, "ticker": ticker, "close": c} for d, c in zip(dates, closes)]


def close_to(value, expected):
    return abs(value - expected) < 1e-9


DATES = ["2026-01-01", "2026-01-02", "2026-01-03"]
instrument = make_series("AAA", [100.0, 105.0, 110.0], DATES)
benchmark = make_series("BBB", [200.0, 205.0, 210.0], DATES)

assert set(index_by_date(instrument)) == set(DATES)

inst_return = calculate_period_return(instrument)
bench_return = calculate_period_return(benchmark)
assert close_to(inst_return, 10.0)
assert close_to(bench_return, 5.0)
assert close_to(calculate_relative_performance(inst_return, bench_return), 5.0)

base = calculate_base_100(instrument)
assert close_to(base[0]["value"], 100.0)
assert close_to(base[-1]["value"], 110.0)

short_benchmark = [benchmark[0], benchmark[2]]
aligned_i, aligned_b = align_series(instrument, short_benchmark)
assert [r["date"] for r in aligned_i] == [DATES[0], DATES[2]]
assert [r["date"] for r in aligned_b] == [DATES[0], DATES[2]]

for bad in ([], make_series("ZZZ", [0.0, 1.0], DATES[:2])):
    for func in (calculate_period_return, calculate_base_100):
        try:
            func(bad)
        except ValueError:
            continue
        raise AssertionError("ValueError expected")

print("All analytics tests passed")
