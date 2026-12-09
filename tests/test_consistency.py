"""TD12 : coherence entre le snapshot (CLI) et la figure Dash."""

from math import isclose

import pytest

from src.dashboard import create_app, create_base_100_figure, snapshot_to_csv
from src.main import build_market_snapshot


@pytest.fixture(scope="module")
def snapshot():
    # Un seul snapshot, reutilise par tous les controles.
    return build_market_snapshot(mode="APPROVED_SAMPLE")


def test_same_dates(snapshot):
    inst_dates = [r["date"] for r in snapshot["instrument_base_100"]]
    bench_dates = [r["date"] for r in snapshot["benchmark_base_100"]]
    assert inst_dates == bench_dates
    assert len(inst_dates) == snapshot["observations"] >= 2


def test_base_100_starts_at_100(snapshot):
    assert isclose(snapshot["instrument_base_100"][0]["value"], 100.0, abs_tol=1e-9)
    assert isclose(snapshot["benchmark_base_100"][0]["value"], 100.0, abs_tol=1e-9)


def test_relative_performance(snapshot):
    assert isclose(
        snapshot["instrument_return"] - snapshot["benchmark_return"],
        snapshot["relative_performance"],
        abs_tol=1e-9,
    )


def test_returns_match_base_100(snapshot):
    # Dernier point base 100 - 100 = rendement de la periode.
    assert isclose(snapshot["instrument_base_100"][-1]["value"] - 100,
                   snapshot["instrument_return"], abs_tol=1e-9)
    assert isclose(snapshot["benchmark_base_100"][-1]["value"] - 100,
                   snapshot["benchmark_return"], abs_tol=1e-9)


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_figure_matches_snapshot(snapshot, theme):
    fig = create_base_100_figure(snapshot, theme, show_benchmark=True)
    inst_trace, bench_trace = fig.data
    assert list(inst_trace.x) == [r["date"] for r in snapshot["instrument_base_100"]]
    assert list(inst_trace.y) == [r["value"] for r in snapshot["instrument_base_100"]]
    assert list(bench_trace.y) == [r["value"] for r in snapshot["benchmark_base_100"]]


def test_benchmark_can_be_hidden(snapshot):
    fig = create_base_100_figure(snapshot, "dark", show_benchmark=False)
    assert [t.name for t in fig.data] == [snapshot["instrument"]]


def test_csv_export(snapshot):
    lines = snapshot_to_csv(snapshot).strip().splitlines()
    assert lines[0] == "date,AAPL,SP500"
    assert len(lines) == snapshot["observations"] + 1


def test_app_builds_without_server(snapshot):
    app = create_app(snapshot)
    assert app.layout is not None
