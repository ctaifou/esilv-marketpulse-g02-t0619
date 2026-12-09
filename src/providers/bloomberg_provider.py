"""MarketPulse Bloomberg provider (TD10): approved sample + LIVE hook."""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CANDIDATE_PATHS = [
    PROJECT_ROOT / "data" / "sample" / "bloomberg_reference_sample.json",
    Path("data/sample/bloomberg_reference_sample.json"),
]

BLOOMBERG_IDENTIFIERS = {
    "AAPL": "AAPL US Equity",
    "SP500": "SPX Index",
}

REQUIRED_FIELDS = (
    "observation_date",
    "open_value",
    "high_value",
    "low_value",
    "close_value",
    "volume_value",
)


def find_approved_sample_path():
    """Return the first existing approved Bloomberg JSON file."""
    for path in CANDIDATE_PATHS:
        if path.exists():
            return path
    raise FileNotFoundError(
        "Approved Bloomberg sample not found. Tried: "
        + ", ".join(str(p) for p in CANDIDATE_PATHS)
    )


def load_approved_payload():
    """Load the approved Bloomberg JSON payload."""
    with open(find_approved_sample_path(), encoding="utf-8") as handle:
        return json.load(handle)


def find_reference_series(payload, provider_identifier):
    """Select a series from the payload using its provider identifier."""
    for series in payload.get("series", []):
        if series.get("provider_identifier") == provider_identifier:
            return series
    raise ValueError(
        f"Approved Bloomberg series not found: {provider_identifier}"
    )


def validate_reference_series(series):
    """Raise ValueError if the series is malformed."""
    if not isinstance(series, dict):
        raise ValueError("Series must be a dictionary.")

    ticker = series.get("canonical_ticker")
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValueError("Series is missing a valid canonical_ticker.")

    observations = series.get("observations")
    if not isinstance(observations, list) or not observations:
        raise ValueError(
            f"Series {ticker} must contain a non-empty list of observations."
        )

    seen_dates = set()
    for index, observation in enumerate(observations):
        if not isinstance(observation, dict):
            raise ValueError(
                f"Observation {index} of {ticker} must be a dictionary."
            )
        for field in REQUIRED_FIELDS:
            if field not in observation or observation[field] is None:
                raise ValueError(
                    f"Observation {index} of {ticker} is missing field: {field}"
                )
        date = observation["observation_date"]
        if date in seen_dates:
            raise ValueError(f"Duplicate date {date} in series {ticker}.")
        seen_dates.add(date)


def normalize_reference_series(series):
    """Convert a Bloomberg wrapper series to canonical observations."""
    validate_reference_series(series)
    ticker = series["canonical_ticker"]
    rows = []
    for observation in series["observations"]:
        rows.append(
            {
                "date": str(observation["observation_date"]),
                "ticker": ticker,
                "open": float(observation["open_value"]),
                "high": float(observation["high_value"]),
                "low": float(observation["low_value"]),
                "close": float(observation["close_value"]),
                "volume": int(float(observation["volume_value"])),
            }
        )
    return sorted(rows, key=lambda row: row["date"])


def fetch_approved_sample_prices(provider_identifier):
    """Return canonical rows from the approved local sample."""
    payload = load_approved_payload()
    series = find_reference_series(payload, provider_identifier)
    return normalize_reference_series(series)


def fetch_raw_bloomberg_history(provider_identifier):
    """LIVE extension point: not implemented, never simulated."""
    raise NotImplementedError("Live Bloomberg access is not implemented.")


def fetch_bloomberg_prices(ticker, mode="APPROVED_SAMPLE"):
    """Entry point: canonical rows for a ticker in the given mode."""
    if ticker not in BLOOMBERG_IDENTIFIERS:
        known = ", ".join(sorted(BLOOMBERG_IDENTIFIERS))
        raise ValueError(f"Unknown ticker '{ticker}'. Known tickers: {known}.")

    provider_id = BLOOMBERG_IDENTIFIERS[ticker]

    if mode == "APPROVED_SAMPLE":
        return fetch_approved_sample_prices(provider_id)
    elif mode == "LIVE":
        _raw = fetch_raw_bloomberg_history(provider_id)
        raise NotImplementedError("Live mode not currently active.")
    else:
        raise ValueError(f"Unrecognized Bloomberg mode: {mode}")