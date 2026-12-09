"""TD11 : build_market_snapshot() refuse moins de deux dates communes."""

import pytest

from src.main import SNAPSHOT_KEYS, build_market_snapshot, compute_snapshot_from_prices

INSTRUMENT = {"ticker": "AAA", "name": "Fictive A"}
BENCHMARK = {"ticker": "BBB", "name": "Fictive B"}


def rows(ticker, dates, closes):
    return [{"date": d, "ticker": ticker, "close": c} for d, c in zip(dates, closes)]


def test_zero_common_date_is_refused():
    a = rows("AAA", ["2026-11-18"], [100])
    b = rows("BBB", ["2026-11-19"], [200])
    with pytest.raises(ValueError):
        compute_snapshot_from_prices(INSTRUMENT, BENCHMARK, a, b)


def test_one_common_date_is_refused():
    a = rows("AAA", ["2026-11-18", "2026-11-19"], [100, 110])
    b = rows("BBB", ["2026-11-19", "2026-11-20"], [200, 210])
    with pytest.raises(ValueError):
        compute_snapshot_from_prices(INSTRUMENT, BENCHMARK, a, b)


def test_two_common_dates_are_accepted():
    a = rows("AAA", ["2026-11-18", "2026-11-19"], [100, 110])
    b = rows("BBB", ["2026-11-18", "2026-11-19"], [200, 210])
    snapshot = compute_snapshot_from_prices(INSTRUMENT, BENCHMARK, a, b)
    assert set(SNAPSHOT_KEYS) <= set(snapshot)
    assert snapshot["observations"] == 2
    assert snapshot["instrument_return"] == pytest.approx(10.0)
    assert snapshot["benchmark_return"] == pytest.approx(5.0)
    assert snapshot["relative_performance"] == pytest.approx(5.0)


def test_real_snapshot_keeps_contract():
    snapshot = build_market_snapshot()
    assert set(SNAPSHOT_KEYS) <= set(snapshot)
    assert snapshot["provider"] == "APPROVED_SAMPLE"
    assert snapshot["instrument"] == "AAPL"
    assert snapshot["benchmark"] == "SP500"
