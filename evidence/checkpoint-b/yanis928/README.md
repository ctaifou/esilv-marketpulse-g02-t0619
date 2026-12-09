# Checkpoint B Evidence - yanis928

- **Repository**: esilv-marketpulse-g02-t0619
- **TD Group**: G02
- **Team**: T0619
- **Date des captures**: 2026-12-09

## Ma contribution TD07-TD08

- TD07 : module `src/analytics.py` (branche `feature/analytics`, PR #5 puis correctif PR #7, fusionnées dans `main`).
- TD08 : vérification réelle du fournisseur Yahoo avec `fetch_prices_for_ticker()` (AAPL, SP500, UNKNOWN) via `scripts/checkpoint_b_yahoo.py`.
- Code review : relecture de la PR #12 (`scripts/validate_analytics.py`, exercice TD07).

## Included Evidence

1. 01_pull_request.png: Pull Request #5 (feature/analytics -> main) "feat: add analytics module", authored by yanis928, reviewed and merged.
2. 02_code_review.png: code review performed by yanis928 on teammate's Pull Request #12 (approved, with comments).
3. 03_yahoo_market_data.png: real Yahoo Finance fetch with fetch_prices_for_ticker() (AAPL and SP500, 21 observations each, canonical 7-key format, UNKNOWN -> ValueError).
4. 04_instrument_benchmark.png: AAPL and SP500 on the same 1mo period and 1d frequency (same dates: True), with AAPL return, SP500 return and relative performance.

## Reproduire

- python scripts/validate_analytics.py
- python scripts/checkpoint_b_yahoo.py data
- python scripts/checkpoint_b_yahoo.py benchmark
