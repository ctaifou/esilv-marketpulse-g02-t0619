"""MarketPulse: construction et affichage du Market Snapshot (TD11).

Ce module est la seule chaine de calcul de l'application :
    Providers -> Analytics -> Snapshot -> CLI / Dash

- build_market_snapshot() acquiert, aligne et calcule UNE fois, puis
  retourne un dictionnaire (le "contrat" partage).
- print_market_snapshot() affiche ce dictionnaire dans le terminal.
- Le dashboard (src/dashboard.py) reutilise le meme dictionnaire, sans
  nouvelle acquisition ni nouveau calcul financier.

Aucun calcul n'est declenche a l'import : tout passe par main().
"""

from pathlib import Path
import json
import sys

# Rendre la racine du depot importable pour que "python src/main.py"
# fonctionne aussi bien que "from src.main import ..." depuis la racine.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analytics import (  # noqa: E402
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)
from src.providers.bloomberg_provider import fetch_bloomberg_prices  # noqa: E402

DATA_DIR = ROOT / "data" / "sample"

PROVIDER_MODE = "APPROVED_SAMPLE"
LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"
MIN_COMMON_DATES = 2

SNAPSHOT_KEYS = (
    "provider",
    "lookback",
    "interval",
    "instrument",
    "benchmark",
    "instrument_name",
    "benchmark_name",
    "observations",
    "first_date",
    "last_date",
    "instrument_return",
    "benchmark_return",
    "relative_performance",
    "instrument_base_100",
    "benchmark_base_100",
)


def load_instruments():
    """Lit instruments.json : metadonnees de l'instrument et du benchmark."""
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as handle:
        return json.load(handle)


def compute_snapshot_from_prices(instrument_meta, benchmark_meta,
                                 instrument_prices, benchmark_prices,
                                 provider_label=PROVIDER_MODE,
                                 lookback=LOOKBACK_LABEL,
                                 interval=INTERVAL_LABEL):
    """Aligne les deux series puis calcule les indicateurs.

    Separee de l'acquisition pour pouvoir etre testee avec des series
    fictives (0, 1 ou 2 dates communes) sans fichier ni reseau.
    """
    aligned_inst, aligned_bench = align_series(instrument_prices,
                                               benchmark_prices)

    if len(aligned_inst) < MIN_COMMON_DATES:
        raise ValueError(
            f"Comparaison impossible : {len(aligned_inst)} date(s) commune(s) "
            f"entre {instrument_meta['ticker']} et {benchmark_meta['ticker']} "
            f"(minimum {MIN_COMMON_DATES})."
        )

    inst_return = calculate_period_return(aligned_inst)
    bench_return = calculate_period_return(aligned_bench)

    return {
        "provider": provider_label,
        "lookback": lookback,
        "interval": interval,
        "instrument": instrument_meta["ticker"],
        "benchmark": benchmark_meta["ticker"],
        "instrument_name": instrument_meta.get("name", instrument_meta["ticker"]),
        "benchmark_name": benchmark_meta.get("name", benchmark_meta["ticker"]),
        "observations": len(aligned_inst),
        "first_date": aligned_inst[0]["date"],
        "last_date": aligned_inst[-1]["date"],
        "instrument_return": inst_return,
        "benchmark_return": bench_return,
        "relative_performance": calculate_relative_performance(inst_return,
                                                               bench_return),
        "instrument_base_100": calculate_base_100(aligned_inst),
        "benchmark_base_100": calculate_base_100(aligned_bench),
    }


def build_market_snapshot(mode=PROVIDER_MODE):
    """Acquiert les deux series (meme mode) et retourne le snapshot."""
    instruments = load_instruments()
    instrument_meta = instruments["instrument"]
    benchmark_meta = instruments["benchmark"]

    instrument_prices = fetch_bloomberg_prices(instrument_meta["ticker"], mode=mode)
    benchmark_prices = fetch_bloomberg_prices(benchmark_meta["ticker"], mode=mode)

    return compute_snapshot_from_prices(
        instrument_meta,
        benchmark_meta,
        instrument_prices,
        benchmark_prices,
        provider_label=mode,
    )


def print_market_snapshot(snapshot):
    """Affiche le snapshot dans le terminal (aucun calcul ici)."""
    inst = snapshot["instrument"]
    bench = snapshot["benchmark"]
    inst_100 = snapshot["instrument_base_100"]
    bench_100 = snapshot["benchmark_base_100"]

    print("=== MarketPulse ===")
    print(f"Provider : {snapshot['provider']}")
    print(f"Period   : {snapshot['lookback']}")
    print(f"Interval : {snapshot['interval']}")
    print()
    print(f"Instrument : {inst} - {snapshot['instrument_name']}")
    print(f"Benchmark  : {bench} - {snapshot['benchmark_name']}")
    print(f"Common dates : {snapshot['observations']} "
          f"({snapshot['first_date']} -> {snapshot['last_date']})")
    print()
    print(f"{inst} period return   : {snapshot['instrument_return']:+.2f} %")
    print(f"{bench} period return : {snapshot['benchmark_return']:+.2f} %")
    print(f"Relative performance  : {snapshot['relative_performance']:+.2f} pts")
    print()
    print("Base 100")
    print(f"{inst:<6} : {inst_100[0]['value']:.2f} -> {inst_100[-1]['value']:.2f}")
    print(f"{bench:<6} : {bench_100[0]['value']:.2f} -> {bench_100[-1]['value']:.2f}")


def main():
    snapshot = build_market_snapshot()
    print_market_snapshot(snapshot)


if __name__ == "__main__":
    main()
