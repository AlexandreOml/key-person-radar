"""H3 and H4 on V, on ml's volatility-only benchmark and on the gap between them.

Owner: quant session. Task QR4 (PARALLEL_SESSIONS.md §12) after the user's decision of
2026-12-02 ("V + repère volatilité", decisions/ml/2026-12-02-v-and-volatility-benchmark.md).

ml publishes, next to the MR1 V, a benchmark that predicts |CAR| from the stock's volatility
alone (and a version with the log market cap), with the same lambda as V, and the gap
V - benchmark: processed/scores/value_benchmark.parquet. A gap near zero means V says nothing
beyond volatility; H3 and H4 are read on the gap, never on V alone.

lambda: ml kept V's lambda (3.018) for the benchmark after seeing that the benchmark's own
lambda (4.89 with sigma, 4.32 with sigma and size) put it above V almost everywhere. Both
are tested here. V and the benchmark are linear in lambda, so the own-lambda benchmark is
bench x lambda_own / lambda_V and its gap v - that; only point values exist for it (the
paired bootstrap intervals belong to the kept version). Scaling does not change the ranks of
the benchmark itself, so only the own-lambda gaps are added.

Scores cover 2015-2023 (train and validation): nothing reads the test period, and the
command refuses later years. No person is ranked: the output is group comparisons only.

    python -m kpr.validation.benchmark_tests [--benchmark PATH] [--out-dir DIR]
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from kpr.build import events as E
from kpr.utils.logging import get_logger
from kpr.validation import event_study as ES
from kpr.validation import hypotheses as H

log = get_logger(__name__)

# From decisions/ml/2026-12-02-v-and-volatility-benchmark.md (table of variants).
LAMBDA_V = 3.018
OWN_LAMBDA = {"bench": 4.89, "bench_size": 4.32}
GAP_OF = {"bench": "gap", "bench_size": "gap_size"}
COLUMNS = ("v_pct", "bench_pct", "gap_pct", "bench_size_pct", "gap_size_pct",
           "gap_own_pct", "gap_size_own_pct")


def add_own_lambda(bench: pd.DataFrame, own: Mapping[str, float] = OWN_LAMBDA,
                   lambda_v: float = LAMBDA_V) -> pd.DataFrame:
    """Benchmark and gap rescaled to the benchmark's own lambda (point values)."""
    out = bench.copy()
    for name, lam in own.items():
        out[f"{name}_own_pct"] = out[f"{name}_pct"] * lam / lambda_v
        out[f"{GAP_OF[name]}_own_pct"] = out["v_pct"] - out[f"{name}_own_pct"]
    return out


def open_years_only(bench: pd.DataFrame, params: Mapping | None = None) -> pd.DataFrame:
    """Refuse any score year inside the test split (§9.5)."""
    params = params or E.load_params()
    test_start = pd.Timestamp(params["splits"]["test"][0]).year
    late = bench["year"] >= test_start
    if late.any():
        raise ValueError(f"{int(late.sum())} rows in the test period (year >= {test_start})")
    return bench


def gap_summary(bench: pd.DataFrame) -> pd.DataFrame:
    """Share of gaps above / below zero and how many intervals exclude zero."""
    rows = []
    for gap in ("gap_pct", "gap_size_pct", "gap_own_pct", "gap_size_own_pct"):
        lo, hi = gap.replace("_pct", "_lo"), gap.replace("_pct", "_hi")
        has_ci = lo in bench and hi in bench
        rows.append({
            "gap": gap, "n": int(bench[gap].notna().sum()),
            "median": bench[gap].median(), "share_above_0": (bench[gap] > 0).mean(),
            "n_ci_above_0": int((bench[lo] > 0).sum()) if has_ci else np.nan,
            "n_ci_below_0": int((bench[hi] < 0).sum()) if has_ci else np.nan,
            "spearman_with_vol": bench[gap].corr(bench["vol_ann"], method="spearman"),
        })
    return pd.DataFrame(rows).set_index("gap")


def h3_controlled(bench: pd.DataFrame, mandates: pd.DataFrame, groups: Mapping[str, str],
                  columns: Sequence[str] = COLUMNS, vol: str = "vol_ann") -> pd.DataFrame:
    """Rank regression per person of each score on founder and media, without and with the
    rank of the stock's volatility as a control (OLS on ranks, two-sided p-values)."""
    p = H.founder_media(H.per_person(bench, [*columns, vol]), mandates, groups)
    p = p[p["group"].isin(["media", "control"])]
    x = pd.DataFrame({"founder": p["founder"].astype(float),
                      "media": (p["group"] == "media").astype(float),
                      "vol_rank": p[vol].rank()})
    rows = []
    for col in columns:
        y = p[col].rank()
        for control, names in (("none", ["founder", "media"]),
                               ("volatility", ["founder", "media", "vol_rank"])):
            row = {"score": col, "control": control, "n": len(p)}
            if len(p) <= len(names) + 1:  # too few persons in the media / control groups
                rows.append(row)
                continue
            fit = sm.OLS(y, sm.add_constant(x[names])).fit()
            for name in names:
                row[f"t_{name}"] = float(fit.tvalues[name])
                row[f"p_{name}"] = float(fit.pvalues[name])
            rows.append(row)
    return pd.DataFrame(rows).set_index(["score", "control"])


def run_all(bench: pd.DataFrame, mandates: pd.DataFrame,
            groups: Mapping[str, str]) -> dict[str, pd.DataFrame]:
    bench = add_own_lambda(open_years_only(bench))
    return {
        "gaps": gap_summary(bench),
        "h3": H.h3_groups(bench, mandates, groups, COLUMNS),
        "h3_controlled": h3_controlled(bench, mandates, groups),
        "h4": H.h4_stability(bench, mandates, COLUMNS),
    }


def main(argv: list[str] | None = None) -> int:
    from kpr.utils.io import data_dir, read_table, use_fixtures

    parser = argparse.ArgumentParser(prog="python -m kpr.validation.benchmark_tests",
                                     description="H3 and H4 on V, benchmark and gap.")
    parser.add_argument("--benchmark", type=Path,
                        help="default: KPR_DATA_DIR/processed/scores/value_benchmark.parquet")
    parser.add_argument("--out-dir", type=Path, help="default: processed/validation/")
    args = parser.parse_args(argv)

    path = args.benchmark or data_dir() / "processed" / "scores" / "value_benchmark.parquet"
    results = run_all(pd.read_parquet(path), read_table("mandates"), ES.company_groups())
    with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 160):
        for name, table in results.items():
            print(f"\n== {name}\n{table.to_string()}")

    out_dir = args.out_dir
    if out_dir is None and not use_fixtures():
        out_dir = data_dir() / "processed" / "validation"
    if out_dir is None:
        log.info("fixtures: nothing written (pass --out-dir)")
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in results.items():
        table.to_csv(out_dir / f"benchmark_{name}.csv")
    log.info("wrote %s", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
