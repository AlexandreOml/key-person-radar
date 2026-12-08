"""Robustness of the main SCAR result: real shocks against placebos, compared by company.

Owner: quant session. Follows decisions/quant/2026-11-30-scar-variant.md. Dossier §7.5,
§11.3, §11.4.

The result of 2026-11-30: mean |SCAR[0,2]| per company, real shocks 0.84 against random
dates 0.74 (paired Wilcoxon p = 0.006, 41 companies). That comparison was ad hoc. This
module makes it a command and checks it three ways:

- **confidence interval by company**: the events of one company are not independent, so
  companies (not events) are drawn with replacement (cluster bootstrap). Two statistics:
  the mean over companies of the per-company gap (real minus placebo mean |SCAR|), and the
  pooled gap (all events of the drawn companies together);
- **windows** CAR[0,1] and CAR[0,5] besides CAR[0,2], each standardised by its own length;
- **p-values**: paired Wilcoxon over companies, two-sided (``p_wilcoxon``) and one-sided
  "real above placebo" (``p_wilcoxon_greater``, the test behind the published p = 0.006);
- **every placebo** of the Q8 file that reads a reaction window after a fake shock
  (random_dates, unrelated_people, wrong_company; time_reversal reads J-10..J-8 and is left
  out).

Train and validation only (§9.5): real events come from ``event_study.select`` (kept, split
train or validation), and a placebo event is kept only if ``placebo.open_period`` holds at
its J0, so no 2024-2025 return is read.

``python -m kpr.validation.scar_robustness`` reads the events table and
`processed/validation/placebo_events.parquet` (on fixtures, the placebos are drawn on the
fly), prints the summary and writes `scar_robustness.csv` and
`scar_robustness_companies.csv` to `processed/validation/` (real data only; ``--out-dir``
otherwise).
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from kpr.build import events as E
from kpr.build import returns as R
from kpr.utils.logging import get_logger
from kpr.validation import event_study as ES
from kpr.validation import placebo as P

log = get_logger(__name__)

WINDOWS: dict[str, tuple[int, int]] = {"0_1": (0, 1), "0_2": (0, 2), "0_5": (0, 5)}
PLACEBOS = ("random_dates", "unrelated_people", "wrong_company")
N_BOOT = 10_000
SEED = 2026
SUMMARY_COLUMNS = [
    "placebo", "window", "n_companies", "n_real", "n_placebo",
    "real_mean", "placebo_mean", "gap", "gap_lo", "gap_hi", "share_boot_le_0",
    "p_wilcoxon", "p_wilcoxon_greater",
    "pooled_real", "pooled_placebo", "pooled_gap", "pooled_gap_lo", "pooled_gap_hi",
]


def add_scars(events: pd.DataFrame, prices: pd.DataFrame, market: pd.DataFrame, *,
              universe=None, params: Mapping | None = None,
              windows: Mapping[str, tuple[int, int]] = WINDOWS) -> pd.DataFrame:
    """`events` (event_id, company_id, j0, ...) plus sigma, car_<w> and scar_<w> per window.

    The normal-return model of quant.yaml is fitted at each J0 (as ``event_study.with_scar``);
    events with fewer than `min_estimation_obs` estimation days get no CAR (§7.4), as in Q8.
    """
    params = params or E.load_params()
    markets = E.Markets(prices, market, universe)
    names = {f"car_{k}": w for k, w in windows.items()}
    base = events.drop(columns=[*names, "sigma", "n_est"], errors="ignore")
    rows = base.dropna(subset=["j0"])
    fits = R.compute_cars(
        rows[["event_id", "company_id", "j0"]], prices, market,
        {c: markets.index_of(c) for c in rows["company_id"].unique()},
        model=params["returns"].get("model", "market"), windows=names,
        estimation_window=tuple(params["returns"]["estimation_window"]),
        sessions_for=markets.sessions)
    out = base.merge(fits[["event_id", *names, "sigma", "n_est"]], on="event_id", how="left")
    short = out["n_est"].fillna(0) < params["filters"]["min_estimation_obs"]
    for k, (lo, hi) in windows.items():
        out.loc[short, f"car_{k}"] = np.nan
        out[f"scar_{k}"] = R.scar(out[f"car_{k}"], out["sigma"], hi - lo + 1)
    return out


def open_placebos(placebo_events: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    """Placebo events whose J0 (or UTC day if J0 is missing) is in the open period."""
    when = placebo_events["j0"].fillna(placebo_events["date_utc"])
    keep = P.open_period(when, params).to_numpy()
    if (~keep).any():
        dropped = placebo_events.loc[~keep, "placebo"].value_counts().to_dict()
        log.warning("dropped placebo events outside train + validation: %s", dropped)
    return placebo_events[keep]


def _company_sums(df: pd.DataFrame, col: str) -> pd.DataFrame:
    x = df.dropna(subset=[col])
    return x.assign(a=x[col].abs()).groupby("company_id")["a"].agg(["sum", "count"])


def company_table(real: pd.DataFrame, placebo: pd.DataFrame, col: str) -> pd.DataFrame:
    """Per company present on both sides: event counts, sums and means of |col|, gap."""
    r, p = _company_sums(real, col), _company_sums(placebo, col)
    t = r.join(p, how="inner", lsuffix="_real", rsuffix="_placebo")
    t["mean_real"] = t["sum_real"] / t["count_real"]
    t["mean_placebo"] = t["sum_placebo"] / t["count_placebo"]
    t["gap"] = t["mean_real"] - t["mean_placebo"]
    return t


def cluster_bootstrap(table: pd.DataFrame, n_boot: int = N_BOOT, seed: int = SEED,
                      level: float = 0.95) -> dict:
    """Company bootstrap of the mean per-company gap and of the pooled gap.

    `table` is a ``company_table``. Each draw takes as many companies as the table has, with
    replacement, and recomputes both statistics. Percentile intervals at `level`;
    `share_boot_le_0` is the share of draws whose mean gap is zero or below (a one-sided
    bootstrap p-value for "real above placebo").
    """
    n = len(table)
    if n < 2:
        return {"gap_lo": np.nan, "gap_hi": np.nan, "share_boot_le_0": np.nan,
                "pooled_gap_lo": np.nan, "pooled_gap_hi": np.nan}
    rng = np.random.default_rng(seed)
    idx = rng.integers(n, size=(n_boot, n))
    gap = table["gap"].to_numpy()[idx].mean(axis=1)

    def pooled(side: str) -> np.ndarray:
        return (table[f"sum_{side}"].to_numpy()[idx].sum(axis=1)
                / table[f"count_{side}"].to_numpy()[idx].sum(axis=1))

    pooled_gap = pooled("real") - pooled("placebo")
    q = [(1 - level) / 2 * 100, (1 + level) / 2 * 100]
    lo, hi = np.percentile(gap, q)
    plo, phi = np.percentile(pooled_gap, q)
    return {"gap_lo": lo, "gap_hi": hi, "share_boot_le_0": float((gap <= 0).mean()),
            "pooled_gap_lo": plo, "pooled_gap_hi": phi}


def compare(real: pd.DataFrame, placebo: pd.DataFrame, col: str, *, n_boot: int = N_BOOT,
            seed: int = SEED) -> dict:
    """One summary row: company means, gap, bootstrap intervals, Wilcoxon, pooled means."""
    t = company_table(real, placebo, col)
    row = {"n_companies": len(t), "n_real": int(t["count_real"].sum()),
           "n_placebo": int(t["count_placebo"].sum()),
           "real_mean": t["mean_real"].mean(), "placebo_mean": t["mean_placebo"].mean(),
           "gap": t["gap"].mean(),
           "p_wilcoxon": stats.wilcoxon(t["gap"]).pvalue if len(t) >= 2 else np.nan,
           "p_wilcoxon_greater": (stats.wilcoxon(t["gap"], alternative="greater").pvalue
                                  if len(t) >= 2 else np.nan),
           "pooled_real": t["sum_real"].sum() / t["count_real"].sum() if len(t) else np.nan,
           "pooled_placebo": (t["sum_placebo"].sum() / t["count_placebo"].sum()
                              if len(t) else np.nan)}
    row["pooled_gap"] = row["pooled_real"] - row["pooled_placebo"]
    row.update(cluster_bootstrap(t, n_boot, seed))
    return row


def run(real: pd.DataFrame, placebo_events: pd.DataFrame, *,
        windows: Mapping[str, tuple[int, int]] = WINDOWS, n_boot: int = N_BOOT,
        seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summary (placebo x window) and per-company table, from events that carry scar_<w>."""
    rows, companies = [], []
    for name in PLACEBOS:
        pl = placebo_events[placebo_events["placebo"] == name]
        if pl.empty:
            continue
        for k in windows:
            col = f"scar_{k}"
            rows.append({"placebo": name, "window": f"[{k.replace('_', ',')}]",
                         **compare(real, pl, col, n_boot=n_boot, seed=seed)})
            companies.append(company_table(real, pl, col).reset_index()
                             .assign(placebo=name, window=f"[{k.replace('_', ',')}]"))
    summary = pd.DataFrame(rows, columns=SUMMARY_COLUMNS)
    per_company = pd.concat(companies, ignore_index=True) if companies else pd.DataFrame()
    return summary, per_company


def main(argv: list[str] | None = None) -> int:
    from kpr.utils.io import data_dir, read_table, use_fixtures

    parser = argparse.ArgumentParser(prog="python -m kpr.validation.scar_robustness",
                                     description="Company bootstrap of the SCAR result.")
    parser.add_argument("--events", type=Path, help="events parquet (default: events table)")
    parser.add_argument("--placebo-events", type=Path,
                        help="default: processed/validation/placebo_events.parquet")
    parser.add_argument("--n-boot", type=int, default=N_BOOT)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out-dir", type=Path, help="default: processed/validation/")
    args = parser.parse_args(argv)

    params = E.load_params()
    events = pd.read_parquet(args.events) if args.events else read_table("events")
    prices, market = read_table("prices"), read_table("market")
    real = ES.select(events)
    if args.placebo_events:
        placebo_events = pd.read_parquet(args.placebo_events)
    elif use_fixtures():
        placebo_events = P.run_placebos(events, read_table("panel"), prices, market,
                                        params=params, seed=args.seed)
    else:
        placebo_events = pd.read_parquet(
            data_dir() / "processed" / "validation" / "placebo_events.parquet")
    placebo_events = open_placebos(placebo_events[placebo_events["placebo"].isin(PLACEBOS)],
                                   params)

    real = add_scars(real, prices, market, params=params)
    placebo_events = pd.concat(
        [add_scars(g, prices, market, params=params)
         for _, g in placebo_events.groupby("placebo", sort=False)], ignore_index=True)
    summary, per_company = run(real, placebo_events, n_boot=args.n_boot, seed=args.seed)
    with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 200):
        print(summary[["placebo", "window", "n_companies", "real_mean", "placebo_mean", "gap",
                       "gap_lo", "gap_hi", "p_wilcoxon", "pooled_gap", "pooled_gap_lo",
                       "pooled_gap_hi"]].to_string(index=False))

    out_dir = args.out_dir
    if out_dir is None and not use_fixtures():
        out_dir = data_dir() / "processed" / "validation"
    if out_dir is None:
        log.info("fixtures: nothing written (pass --out-dir)")
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_dir / "scar_robustness.csv", index=False)
    per_company.to_csv(out_dir / "scar_robustness_companies.csv", index=False)
    log.info("wrote %s", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
