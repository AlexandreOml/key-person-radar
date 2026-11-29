"""Load FNSPID headlines (fallback tone source).

Owner: data session. Task D8 in PARALLEL_SESSIONS.md §7. Dossier §5.7, §8.3.

FNSPID (Hugging Face dataset Zihan1004/FNSPID) gives financial news titles linked to US
tickers until 2023. We read `Stock_news/All_external.csv` (5.7 GB, until June 2020) and
`Stock_news/nasdaq_exteral_data.csv` (23 GB with full texts, until December 2023), keeping
only date (UTC), title, ticker, URL and publisher (dossier §8.3 works on titles only).

  python -m kpr.collect.fnspid --download   # resumable download to raw/fnspid/
  python -m kpr.collect.fnspid --subset     # keep the rows that concern our universe

The subset keeps a title when its ticker is one of our US tickers or when it contains one of
the persons' aliases, and saves raw/fnspid/subset.parquet (person matching is done later,
per use: headlines for D12, daily counts if FNSPID replaces GDELT in D8).
Limit: FNSPID only covers US tickers, so European companies are matched through aliases in
titles only.
"""

from __future__ import annotations

import argparse
import os

import pandas as pd
import requests

from kpr.collect.common import append_collection_log, load_persons, load_universe, user_agent
from kpr.utils.io import raw_dir
from kpr.utils.logging import get_logger

log = get_logger(__name__)

BASE = "https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/"
# All_external.csv stops in June 2020; nasdaq_exteral_data.csv (with full texts, 23 GB) goes
# to December 2023. Both are read as streams, keeping only the title columns.
FILES = ("All_external.csv", "nasdaq_exteral_data.csv")
URL = BASE + FILES[0]
FILE = FILES[0]
COLUMNS = ["Date", "Article_title", "Stock_symbol", "Url", "Publisher"]


def download(url: str = URL, attempts: int = 30, file: str = FILE) -> str:
    """Resumable download (HTTP Range) to raw/fnspid/All_external.csv, retried on cuts."""
    import time

    for i in range(attempts):
        try:
            return _download_once(url, file)
        except (requests.ConnectionError, requests.exceptions.ChunkedEncodingError,
                requests.Timeout) as exc:
            log.warning("download cut (%s), resuming (%d / %d)", exc.__class__.__name__,
                        i + 1, attempts)
            time.sleep(5)
    raise RuntimeError("FNSPID download failed after repeated cuts; rerun to resume")


def _download_once(url: str, file: str) -> str:
    path = raw_dir("fnspid") / file
    part = path.with_suffix(".part")
    if path.exists():
        return str(path)
    done = part.stat().st_size if part.exists() else 0
    headers = {"User-Agent": user_agent()}
    if done:
        headers["Range"] = f"bytes={done}-"
    with requests.get(url, headers=headers, stream=True, timeout=120) as r:
        if r.status_code == 416:  # already complete
            os.replace(part, path)
            return str(path)
        r.raise_for_status()
        mode = "ab" if done and r.status_code == 206 else "wb"
        total = int(r.headers.get("Content-Length", 0)) + (done if mode == "ab" else 0)
        written = done if mode == "ab" else 0
        with open(part, mode) as fh:
            for block in r.iter_content(chunk_size=8 << 20):
                fh.write(block)
                written += len(block)
                if written // (500 << 20) != (written - len(block)) // (500 << 20):
                    log.info("downloaded %.1f / %.1f GB", written / 1e9, total / 1e9)
    os.replace(part, path)
    append_collection_log("fnspid", file=file, bytes=written)
    return str(path)


def alias_pattern(aliases: list[str]) -> str:
    """Case-insensitive regex alternation of aliases, longest first, on word boundaries."""
    import re

    uniq = sorted({a.strip().lower() for a in aliases if a.strip()}, key=len, reverse=True)
    return r"\b(?:" + "|".join(re.escape(a) for a in uniq) + r")\b"


def subset(path: str, tickers: set[str], aliases: list[str]) -> pd.DataFrame:
    """Stream the CSV row by row and keep rows of our tickers or naming one of our persons.

    The 23 GB file holds full article texts: the csv module reads one row at a time, so memory
    stays flat (pandas chunks of full texts exhausted the machine's memory).
    """
    import csv
    import re
    import sys

    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    rx = re.compile(alias_pattern(aliases))
    kept: list[tuple] = []
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        idx = [header.index(c) for c in COLUMNS]
        width = max(idx)
        for n, row in enumerate(reader, 1):
            if len(row) <= width:
                continue
            date_, title, ticker, url, publisher = (row[i] for i in idx)
            if ticker in tickers or rx.search(title.lower()):
                kept.append((date_, title, ticker, url, publisher))
            if n % 1_000_000 == 0:
                log.info("%s: %d rows read, %d kept so far", path.rsplit("\\", 1)[-1], n,
                         len(kept))
    df = pd.DataFrame(kept, columns=COLUMNS)
    df["date_utc"] = pd.to_datetime(df["Date"].str.replace(" UTC", "", regex=False),
                                    errors="coerce", utc=True).dt.tz_localize(None)
    return df.drop(columns=["Date"]).rename(columns={
        "Article_title": "title", "Stock_symbol": "ticker", "Url": "url",
        "Publisher": "publisher"})


def subset_cached(file: str, tickers: set[str], aliases: list[str]) -> pd.DataFrame:
    """Subset of one FNSPID file, cached in raw/fnspid/subset_<file>.parquet."""
    out = raw_dir("fnspid") / f"subset_{file.removesuffix('.csv')}.parquet"
    if out.exists():
        return pd.read_parquet(out)
    df = subset(str(raw_dir("fnspid") / file), tickers, aliases)
    df.to_parquet(out, index=False)
    return df


def daily_counts(sub: pd.DataFrame, persons: list[dict]) -> pd.DataFrame:
    """Titles naming each person per UTC day (person_id, date, n_articles), from the subset."""
    import re

    by_person: dict[str, list[str]] = {}
    for p in persons:
        by_person.setdefault(p["person_id"], [])
        by_person[p["person_id"]] += [a for a in (p.get("aliases") or []) if a.strip()]
    titles = sub["title"].fillna("").str.lower()
    days = sub["date_utc"].dt.normalize()
    frames = []
    for pid, aliases in by_person.items():
        if not aliases:
            continue
        rx = re.compile(alias_pattern(aliases))
        hit = titles.map(lambda t, rx=rx: bool(rx.search(t)))
        if hit.any():
            c = days[hit].value_counts()
            frames.append(pd.DataFrame({"person_id": pid, "date": c.index,
                                        "n_articles": c.values.astype("int64")}))
    if not frames:
        return pd.DataFrame(columns=["person_id", "date", "n_articles"])
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["person_id", "date"]).reset_index(drop=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kpr.collect.fnspid")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--subset", action="store_true")
    parser.add_argument("--daily", action="store_true",
                        help="per-person daily title counts from the subset (task D8)")
    args = parser.parse_args(argv)
    if not (args.download or args.subset or args.daily):
        parser.error("choose --download, --subset and/or --daily")
    if args.download:
        for f in FILES:
            log.info("FNSPID file ready: %s", download(BASE + f, file=f))
    if args.subset:
        tickers = {c["ticker"] for c in load_universe() if c["region"] == "US"}
        aliases = [a for p in load_persons() for a in (p.get("aliases") or [])]
        parts = [subset_cached(f, tickers, aliases) for f in FILES
                 if (raw_dir("fnspid") / f).exists()]
        df = pd.concat(parts, ignore_index=True)
        df = df.drop_duplicates(["url", "title"]).reset_index(drop=True)
        out = raw_dir("fnspid") / "subset.parquet"
        df.to_parquet(out, index=False)
        append_collection_log("fnspid", subset_rows=len(df))
        log.info("subset: %d titles -> %s", len(df), out)
    if args.daily:
        sub = pd.read_parquet(raw_dir("fnspid") / "subset.parquet")
        counts = daily_counts(sub, load_persons())
        out = raw_dir("fnspid") / "daily_counts.parquet"
        counts.to_parquet(out, index=False)
        append_collection_log("fnspid", daily_rows=len(counts),
                              persons=counts["person_id"].nunique())
        log.info("daily counts: %d person-days for %d persons, %s .. %s -> %s", len(counts),
                 counts["person_id"].nunique(), counts["date"].min(), counts["date"].max(), out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
