"""Download Fama-French daily 3 factors (US and Developed Europe) into the ff_factors table.

Owner: data session. Task D14 in PARALLEL_SESSIONS.md §7. Dossier §7.5, §11.4.
Source: Kenneth French data library, "Fama/French 3 Factors [Daily]" and
"Fama/French Developed Europe 3 Factors [Daily]" (free zip/CSV, no key). The CSVs are in
percent: divide by 100 (kpr.build.returns.read_ff3_csv already does this).

- The zip files are cached in raw/french/ with their CSV; `--refresh` downloads them again
  (the library is updated monthly).
- Days coded -99.99 (missing in the European file) are dropped: the table has no missing
  values by contract.
- French computes the European factors in US dollars. This matters only for the FF3
  robustness variant of dossier §11.4.

Usage: python -m kpr.collect.ff_factors [--refresh]
"""

from __future__ import annotations

import argparse
import io
import os
import zipfile

import pandas as pd
import requests

from kpr.build.returns import read_ff3_csv
from kpr.collect.common import append_collection_log, load_params, user_agent
from kpr.utils.io import raw_dir, write_table
from kpr.utils.logging import get_logger

log = get_logger(__name__)

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {"US": "F-F_Research_Data_Factors_daily_CSV.zip",
         "EU": "Europe_3_Factors_Daily_CSV.zip"}
MISSING = -99.99 / 100.0


def fetch_csv(zip_name: str, refresh: bool = False) -> str:
    """Download (once) and extract the CSV of a French library zip; return the CSV path."""
    folder = raw_dir("french")
    zpath = folder / zip_name
    if refresh or not zpath.exists():
        resp = requests.get(BASE + zip_name, headers={"User-Agent": user_agent()}, timeout=120)
        resp.raise_for_status()
        tmp = zpath.with_suffix(".tmp")
        tmp.write_bytes(resp.content)
        os.replace(tmp, zpath)
    with zipfile.ZipFile(io.BytesIO(zpath.read_bytes())) as z:
        name = z.namelist()[0]
        csv_path = folder / name
        csv_path.write_bytes(z.read(name))
    return str(csv_path)


def to_table(factors: pd.DataFrame, region: str, start: str, end: str) -> pd.DataFrame:
    """Contract layout (region, date, mkt_rf, smb, hml, rf) for one region and the period."""
    f = factors.loc[(factors.index >= start) & (factors.index <= end)]
    f = f[~(f.isin([MISSING]).any(axis=1)) & f.notna().all(axis=1)]
    out = f.reset_index().rename(columns={"index": "date"})
    out.insert(0, "region", region)
    return out[["region", "date", "mkt_rf", "smb", "hml", "rf"]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kpr.collect.ff_factors")
    parser.add_argument("--refresh", action="store_true", help="download the zips again")
    args = parser.parse_args(argv)
    period = load_params()["period"]
    frames = []
    for region, zip_name in FILES.items():
        factors = read_ff3_csv(fetch_csv(zip_name, args.refresh))
        t = to_table(factors, region, period["start"], period["end"])
        log.info("%s: %d days, %s .. %s", region, len(t), t["date"].min().date(),
                 t["date"].max().date())
        frames.append(t)
    df = pd.concat(frames, ignore_index=True)
    write_table(df, "ff_factors")
    append_collection_log("french", rows=len(df), regions=list(FILES))
    log.info("ff_factors: %d rows", len(df))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
