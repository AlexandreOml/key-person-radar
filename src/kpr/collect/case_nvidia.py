"""Data of the Nvidia 2026 case study (quant task Q12, dossier §11.6), kept out of the study.

Owner: data session. Request coordination/inbox/data/2026-11-27-quant-nvidia-2026-data.md.

The study tables stop at 2025-12-31 (events.py refuses later dates). The case needs 2026, so
its data are written to three separate files under interim/case_nvidia/, never to the shared
tables, with the columns of the frozen contracts so that quant can read them as such:

- `views_2026.parquet` (wiki_views columns): page_id = jensen_huang, 2025-01-01 to the last
  complete day; 2025 gives the 60-day reference of the z-score. Same method as
  kpr.collect.wiki (English page plus its former titles, missing days stay missing).
- `prices_2025_2026.parquet` (prices columns): NVDA, AMD, INTC, ASML, 2024-06-01 to the last
  complete day (the estimation window needs 250 sessions before the event). Same method as
  kpr.collect.prices (adjusted close, log returns, split-adjusted shares).
- `market_2025_2026.parquet` (market columns), same dates: ^GSPC and ^STOXX (STOXX Europe
  600), the indices of the study, plus two indices in which Nvidia weighs little or nothing,
  because NVDA is about 10 % of the S&P 500 and biases the market model on its own shock:
  ^SPXEW (S&P 500 Equal Weight, NVDA about 0.2 %) and XMAG (Defiance Large Cap ex-Mag 7 ETF,
  no NVDA, from 2024-10-22). See decisions/data/2026-12-08-case-nvidia.md.

The last day is the last complete one (yesterday by default): today's bar of an open market
is intraday. Raw downloads are cached in raw/case_nvidia/ (yfinance) and
raw/wikipedia_pageviews/ (keys include the dates), apart from the study's caches.

Usage: python -m kpr.collect.case_nvidia [--end YYYY-MM-DD] [--refresh]
"""

from __future__ import annotations

import argparse
import os
import time

import pandas as pd
import yfinance as yf

from kpr.collect import prices as P
from kpr.collect import wiki as W
from kpr.collect.common import append_collection_log, http_session, load_universe
from kpr.schemas import validate
from kpr.utils.io import data_dir, raw_dir
from kpr.utils.logging import get_logger

log = get_logger(__name__)

PERSON = "jensen_huang"
COMPANIES = ("NVDA", "AMD", "INTC", "ASML")
INDICES = ("^GSPC", "^STOXX", "^SPXEW", "XMAG")
VIEWS_START = "2025-01-01"
PRICES_START = "2024-06-01"
FILES = {"wiki_views": "views_2026.parquet", "prices": "prices_2025_2026.parquet",
         "market": "market_2025_2026.parquet"}
CACHE = "case_nvidia"


def case_dir():
    return data_dir() / "interim" / "case_nvidia"


def last_complete_day(today: pd.Timestamp | None = None) -> str:
    today = pd.Timestamp.today().normalize() if today is None else pd.Timestamp(today)
    return (today - pd.DateOffset(days=1)).date().isoformat()


def _exclusive(end: str) -> str:
    return (pd.Timestamp(end) + pd.DateOffset(days=1)).date().isoformat()


def fetch_history(ticker: str, start: str, end: str, refresh: bool = False) -> pd.DataFrame:
    """Daily bars as in kpr.collect.prices, for [start, end], in this case's own cache."""
    path = raw_dir(CACHE) / f"{P._safe(ticker)}_{start}_{end}_history.parquet"
    if path.exists() and not refresh:
        return pd.read_parquet(path)
    hist = yf.Ticker(ticker).history(start=start, end=_exclusive(end), auto_adjust=False,
                                     actions=True)
    if hist.empty:
        raise RuntimeError(f"yfinance returned no prices for {ticker}")
    hist.index = pd.DatetimeIndex(hist.index.tz_localize(None).normalize(), name="date")
    P._write_parquet(hist, path)
    append_collection_log(CACHE, kind="history", ticker=ticker, rows=len(hist),
                          first=hist.index.min(), last=hist.index.max())
    time.sleep(0.5)
    return hist


def fetch_shares(ticker: str, start: str, end: str, refresh: bool = False) -> pd.Series:
    path = raw_dir(CACHE) / f"{P._safe(ticker)}_{start}_{end}_shares.parquet"
    if path.exists() and not refresh:
        return pd.read_parquet(path)["shares"]
    try:
        s = yf.Ticker(ticker).get_shares_full(start=start, end=_exclusive(end))
    except Exception as exc:  # noqa: BLE001 - yfinance raises many kinds of errors here
        log.warning("no share count for %s: %s", ticker, exc)
        s = None
    if s is None or len(s) == 0:
        s = pd.Series(dtype=float)
    else:
        s.index = pd.DatetimeIndex(s.index.tz_localize(None).normalize())
    s = s.groupby(level=0).last().rename("shares")
    s.index.name = "date"
    P._write_parquet(s.to_frame(), path)
    time.sleep(0.5)
    return s


def clip(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Rows within [start, end]; a bar after `end` (e.g. today's intraday one) is dropped."""
    keep = (df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))
    return df[keep].reset_index(drop=True)


def case_prices(start: str, end: str, refresh: bool = False) -> pd.DataFrame:
    tickers = {c["company_id"]: c["ticker"] for c in load_universe()}
    frames = []
    for cid in COMPANIES:
        t = tickers[cid]
        frames.append(P.build_prices(cid, fetch_history(t, start, end, refresh),
                                     fetch_shares(t, start, end, refresh)))
    return clip(pd.concat(frames, ignore_index=True), start, end)


def case_market(start: str, end: str, refresh: bool = False) -> pd.DataFrame:
    frames = [P.build_index(i, fetch_history(i, start, end, refresh)) for i in INDICES]
    return clip(pd.concat(frames, ignore_index=True), start, end)


def case_views(start: str, end: str) -> pd.DataFrame:
    pages = W.page_list()
    pages = pages[pages["page_id"] == PERSON]
    session = http_session()
    views = {}
    for r in pages.itertuples():
        found = W.fetch_redirects(session, r.lang, [r.title])
        moved = set(W.keep_moved(session, r.lang, found.get(r.title, [])))
        titles = [r.title, *[t for t in found.get(r.title, []) if t in moved]]
        views[(r.page_id, r.lang)] = W.page_views(session, r.lang, titles, start, end)
        log.info("%s %s: titles %s", r.page_id, r.lang, titles)
    return W.build_table(pages, views, start, end)


def write(df: pd.DataFrame, table: str) -> None:
    validate(df, table)
    path = case_dir() / FILES[table]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, path)
    log.info("%s: %d rows, %s .. %s", path, len(df), df["date"].min().date(),
             df["date"].max().date())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kpr.collect.case_nvidia")
    parser.add_argument("--end", default=last_complete_day(),
                        help="last day included (default: yesterday, the last complete day)")
    parser.add_argument("--refresh", action="store_true", help="download the prices again")
    args = parser.parse_args(argv)

    write(case_views(VIEWS_START, args.end), "wiki_views")
    write(case_prices(PRICES_START, args.end, args.refresh), "prices")
    write(case_market(PRICES_START, args.end, args.refresh), "market")
    append_collection_log(CACHE, kind="tables", end=args.end, folder=str(case_dir()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
