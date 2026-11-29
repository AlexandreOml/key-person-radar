"""Prices and pageviews for companies outside the universe that host natural experiments.

Owner: data session. Task DR3 (PARALLEL_SESSIONS.md §12.1), quant's request of 2026-11-27.
Dossier §11.2 ("le pipeline est générique"): these companies serve the ex ante validation
only and never enter the 60-company study tables.

- Same sources and caches as kpr.collect.prices (yfinance) and kpr.collect.wiki (REST API).
- Written outside the frozen tables, with the same columns:
  interim/natural_experiments/prices.parquet (prices schema) and
  interim/natural_experiments/wiki_views.parquet (wiki_views schema; company pages are
  company_<company_id>, person pages use the name slug of config/natural_experiments.csv).
- The market index of these US companies is ^GSPC, already in the `market` table.

Usage: python -m kpr.collect.extra_companies
"""

from __future__ import annotations

import argparse

import pandas as pd

from kpr.collect.common import append_collection_log, http_session, load_params
from kpr.collect.prices import build_prices, fetch_history, fetch_shares
from kpr.collect.wiki import API_START, build_table, page_views
from kpr.schemas import validate
from kpr.utils.io import data_dir
from kpr.utils.logging import get_logger

log = get_logger(__name__)

# company_id = ticker as used in config/natural_experiments.csv
COMPANIES = {
    "MCD": {"ticker": "MCD", "wiki": "McDonald's"},
    "CMG": {"ticker": "CMG", "wiki": "Chipotle_Mexican_Grill"},
    "UNH": {"ticker": "UNH", "wiki": "UnitedHealth_Group"},
}
# Persons of these events without a mandate in persons.yaml. Brian Thompson (NE022) has no
# page of his own before his death (only "Killing of Brian Thompson"), so no series.
PERSONS = {"steve_easterbrook": "Steve_Easterbrook"}


def collect_prices(refresh: bool = False) -> pd.DataFrame:
    frames = []
    for cid, c in COMPANIES.items():
        frames.append(build_prices(cid, fetch_history(c["ticker"], refresh),
                                   fetch_shares(c["ticker"], refresh)))
    return pd.concat(frames, ignore_index=True)


def collect_views(session, start: str, end: str) -> pd.DataFrame:
    pages = pd.DataFrame(
        [{"page_id": f"company_{cid}", "lang": "en", "title": c["wiki"]}
         for cid, c in COMPANIES.items()]
        + [{"page_id": pid, "lang": "en", "title": t} for pid, t in PERSONS.items()])
    views = {(r.page_id, r.lang): page_views(session, r.lang, [r.title], start, end)
             for r in pages.itertuples()}
    return build_table(pages, views, start, end)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kpr.collect.extra_companies")
    parser.add_argument("--refresh", action="store_true", help="download prices again")
    args = parser.parse_args(argv)

    out = data_dir() / "interim" / "natural_experiments"
    out.mkdir(parents=True, exist_ok=True)

    prices = collect_prices(args.refresh)
    validate(prices, "prices")
    prices.to_parquet(out / "prices.parquet", index=False)

    end = load_params()["period"]["end"]
    views = collect_views(http_session(), API_START, end)
    validate(views, "wiki_views")
    views.to_parquet(out / "wiki_views.parquet", index=False)

    append_collection_log("extra_companies", prices=len(prices), views=len(views),
                          companies=sorted(COMPANIES), persons=sorted(PERSONS))
    log.info("prices: %d rows (%s); wiki_views: %d rows -> %s", len(prices),
             prices.groupby("company_id")["date"].agg(["min", "max"]).to_dict("index"),
             len(views), out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
