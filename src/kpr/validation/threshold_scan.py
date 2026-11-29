"""How many shocks each set of detection thresholds gives.

Owner: quant session. Requested by the user on 2026-11-29 after the first real run (26 shocks,
15 usable with the news-confirmed rule of dossier §7.2). Since then the main sample is
attention-only (quant.yaml) and the news-confirmed rule a robustness variant; both funnels come
from this scan. The events pipeline is re-run for each threshold set and only counts are
reported (funnel of §7.4, splits of §9.5, regions, concentration on one person). No CAR is
read, so the test split stays closed.

``z_news_min: None`` drops the news-spike condition and ``min_articles: None`` the article
count (see ``events.detect_shocks``).

    python -m kpr.validation.threshold_scan [--out processed/validation/threshold_scan.csv]
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from kpr.build import events as E
from kpr.build import splits as S
from kpr.utils.logging import get_logger
from kpr.validation import final_numbers as F
from kpr.validation import natural_experiments as ne

log = get_logger(__name__)

TABLE_NAMES = ("panel", "prices", "market", "earnings", "wiki_views", "gdelt_daily")

# name -> (z_wiki_min, z_news_min, min_articles); "attention_only" is quant.yaml (main sample),
# "news_confirmed" the dossier's rule (robustness.news_confirmed).
VARIANTS: dict[str, tuple[float, float | None, int | None]] = {
    "attention_only": (3.0, None, None),
    "news_confirmed": (3.0, 2.0, 3),
    "news_1.5_art_2": (3.0, 1.5, 2),
    "news_1.5_art_1": (3.0, 1.5, 1),
    "art_1_only": (3.0, None, 1),
    "wiki_2.5_news_1.5_art_2": (2.5, 1.5, 2),
    "wiki_4_no_news": (4.0, None, None),
}


def variant_params(z_wiki_min: float, z_news_min: float | None,
                   min_articles: int | None) -> dict:
    return E.load_params({"shocks": {"z_wiki_min": z_wiki_min, "z_news_min": z_news_min,
                                     "min_articles": min_articles}})


def count(events: pd.DataFrame, n_peak_days: int, regions: Mapping[str, str]) -> dict:
    """Funnel, splits, regions and concentration of one events table (counts only)."""
    out = {"n_peak_days": n_peak_days}
    if events.empty:
        return {**out, "n_shocks_raw": 0, "n_events_usable": 0}
    out |= {k: v for k, v in F.funnel(events).items()
            if k.startswith(("n_shocks", "n_removed", "n_events"))}
    out |= {k: v for k, v in F.split_numbers(events).items() if not k.endswith("_detected")}
    kept = events[~events["excluded"].astype(bool)]
    region = kept["company_id"].map(regions)
    top = kept["person_id"].value_counts()
    out |= {
        "n_us": int((region == "US").sum()), "n_eu": int((region == "EU").sum()),
        "n_with_news": int((kept["n_articles"] > 0).sum()),
        "n_persons": int(kept["person_id"].nunique()),
        "n_companies": int(kept["company_id"].nunique()),
        "top_person": top.index[0] if len(top) else None,
        "top_person_share": round(float(top.iloc[0] / len(kept)), 3) if len(top) else None,
    }
    return out


def with_splits(raw: pd.DataFrame, candidates: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    """``events.finalize`` without the schema check: with no news condition, z_news is missing
    on shocks without articles, which the frozen events table does not allow."""
    ev = raw.copy()
    ev["is_natural_experiment"] = E.flag_natural_experiments(ev, candidates).to_numpy()
    return S.assign_splits(ev, params["splits"], params["splits"]["gap_sessions"])


def scan(tables: Mapping[str, pd.DataFrame],
         variants: Mapping[str, tuple] | None = None,
         universe: Mapping | None = None,
         regions: Mapping[str, str] | None = None) -> pd.DataFrame:
    """One row of counts per threshold set."""
    variants = variants or VARIANTS
    regions = F.load_regions() if regions is None else regions
    candidates = ne.load_candidates()
    rows = []
    for name, (zw, zn, na) in variants.items():
        params = variant_params(zw, zn, na)
        peaks = int(E.detect_shocks(tables["panel"], params)["n_peak_days"].sum())
        raw = E.build_events(**{n: tables[n] for n in TABLE_NAMES}, universe=universe,
                             params=params)
        events = with_splits(raw, candidates, params) if len(raw) else raw
        row = {"variant": name, "z_wiki_min": zw, "z_news_min": zn, "min_articles": na}
        rows.append(row | count(events, peaks, regions))
        log.info("%s: %d shocks, %d usable", name, rows[-1]["n_shocks_raw"],
                 rows[-1]["n_events_usable"])
    return pd.DataFrame(rows).set_index("variant")


def main(argv: list[str] | None = None) -> int:
    from kpr.utils.io import read_table, use_fixtures

    parser = argparse.ArgumentParser(prog="python -m kpr.validation.threshold_scan",
                                     description="Shock counts for relaxed thresholds.")
    parser.add_argument("--out", type=Path, help="write the table as CSV here")
    args = parser.parse_args(argv)

    tables = {n: read_table(n) for n in TABLE_NAMES}
    table = scan(tables)
    with pd.option_context("display.width", 200, "display.max_columns", None):
        print(table.to_string())
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(args.out)
        log.info("wrote %s%s", args.out, " (fixtures)" if use_fixtures() else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
