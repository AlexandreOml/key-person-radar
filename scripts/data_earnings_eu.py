"""Fill config/earnings_manual.csv from companies' official financial-calendar pages.

Owner: data session. Follow-up of task D9 (dossier §5.6): the user asked the data session to
complete the European earnings dates itself, with the source of every date.

Each source below is a public page of the company's own website (or its archived copy on the
Wayback Machine) that states the date of one results release. The script reads the date on
the page, never infers it, and writes one row per release with `source` = the page URL in the
note and `checked_by: claude-data`. Rows already checked by a person are never overwritten.
Raw pages are not kept, only the extracted dates (raw/earnings_pages/<company>.json).

Usage: python scripts/data_earnings_eu.py [--only MC KER ...]
"""
# ruff: noqa: E501  (source URLs are kept on one line)

from __future__ import annotations

import argparse
import json
import re
import time

import pandas as pd
import requests

from kpr.collect.common import user_agent
from kpr.collect.earnings import COLUMNS, MANUAL_CSV, calendar_quarter, read_manual
from kpr.utils.io import raw_dir

YEARS = range(2014, 2026)
CHECKED_BY = "claude-data"


def lvmh_pages() -> list[tuple[str, str]]:
    """(period label, URL) of LVMH's event pages, e.g. /en/financial-calendar/2019-q1-revenue."""
    slugs = [("Q4", "full-year-results"), ("Q1", "q1-revenue"), ("Q2", "first-half-results"),
             ("Q3", "q3-revenue")]
    return [(f"{y} {q} release", f"https://www.lvmh.com/en/financial-calendar/{y}-{s}")
            for y in YEARS for q, s in slugs]


def lvmh_date(html: str, year_label: str) -> str | None:
    """The page's single MM.DD.YYYY date; the full-year results of year Y come out in Y+1."""
    label_year, q = year_label.split()[:2]
    want = int(label_year) + (1 if q == "Q4" else 0)
    found = {m for m in re.findall(r"\b(\d\d)\.(\d\d)\.(20\d\d)\b", html) if int(m[2]) == want}
    if len(found) != 1:
        return None
    mm, dd, yyyy = found.pop()
    return f"{yyyy}-{mm}-{dd}"


STELLANTIS_LIST = "https://www.stellantis.com/en/news/press-releases"
MONTHS = ("January February March April May June July August September October November "
          "December").split()
# FCA (2014-2020): official press releases whose title states the results date, as archived
# on the Wayback Machine (FCA's site is gone). Only dates written in the title are used.
FCA_ANNOUNCEMENTS = [
    ("2015-04-29", "Q1", "FiatDocuments/2015/april/FCA_to_announce_First_Quarter_2015_financial_results_on_April_29.pdf"),
    ("2016-04-26", "Q1", "FiatDocuments/2016/april/FCA_to_announce_First_Quarter_2016_financial_results_on_April_26.pdf"),
    ("2016-07-27", "Q2", "FiatDocuments/2016/july/FCA_to_Announce_Second_Quarter_2016_Financial_Results_on_July_27.pdf"),
    ("2016-10-25", "Q3", "FiatDocuments/2016/october/FCA_to_Announce_Third_Quarter_2016_Financial_Results_on_October_25.pdf"),
    ("2017-04-26", "Q1", "FiatDocuments/2017/april/FCA_to_announce_2017_First_Quarter_Results_on_April_26.pdf"),
    ("2019-10-31", "Q3", "FiatDocuments/2019/october/FCA_to_announce_Third_Quarter_2019_financial_results_on_October_31.pdf"),
    ("2020-02-06", "Q4", "FiatDocuments/2020/january/FCA_to_announce_2019_Full_Year_and_Fourth_Quarter_Results_on_February_6.pdf"),
    ("2020-07-31", "Q2", "FiatDocuments/2020/july/FCA_to_announce_Second_Quarter_2020_financial_results_on_July_31.pdf"),
    ("2020-10-28", "Q3", "FiatDocuments/2020/october/FCA_to_announce_Third_Quarter_2020_financial_results_on_October_28.pdf"),
]
FCA_BASE = "https://web.archive.org/web/2020/https://www.fcagroup.com/en-US/media_center/fca_press_release/"


def stellantis_records() -> list[dict]:
    """Results releases (2021+) from Stellantis's official press-release list: the release
    itself when listed, else the date stated in the media advisory announcing it."""
    session = requests.Session()
    session.headers["User-Agent"] = user_agent()
    html = session.get(STELLANTIS_LIST, timeout=60).text
    parts = [x.strip() for x in re.sub(r"<[^>]+>", "|", html).split("|") if x.strip()]
    mon = "(" + "|".join(MONTHS) + ")"
    items = []
    for i, x in enumerate(parts):
        m = re.fullmatch(mon + r" (\d{1,2}), (20\d\d)", x)
        if m:
            title = next((q for q in parts[i + 1:i + 8] if len(q) > 25), "")
            day = f"{m.group(3)}-{MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
            items.append((day, title))
    out: dict[str, dict] = {}
    for day, title in items:
        direct = re.match(r"(First|Second|Third) Quarter (20\d\d) (Shipments and Revenues|"
                          r"Financial Results)$|Full Year 2020 Results for FCA and Groupe PSA$|"
                          r"Stellantis Reports .* Q3 2025 Shipments and Net Revenues$|"
                          r"Stellantis Publishes Preliminary and Unaudited Key Figures", title)
        adv = re.search(r"to Announce (.+?) on " + mon + r" (\d{1,2})", title)
        if direct:
            out[day] = {"date": day, "label": title[:60], "how": "release listed"}
        elif adv:
            y = int(day[:4])
            mm = MONTHS.index(adv.group(2)) + 1
            if mm < int(day[5:7]):
                y += 1
            d2 = f"{y}-{mm:02d}-{int(adv.group(3)):02d}"
            out.setdefault(d2, {"date": d2, "label": adv.group(1)[:60],
                                "how": f"date stated in the media advisory of {day}"})
    return [{"company_id": "STLAM", "url": STELLANTIS_LIST, "status": 200, "seen": STELLANTIS_LIST,
             "date": v["date"], "label": f"{v['date'][:4]} {v['label']} ({v['how']})"}
            for v in sorted(out.values(), key=lambda v: v["date"])]


def fca_records() -> list[dict]:
    return [{"company_id": "STLAM", "url": FCA_BASE + path, "seen": FCA_BASE + path,
             "status": 200, "date": d, "label": f"{d[:4]} FCA {q} results (date in the title)"}
            for d, q, path in FCA_ANNOUNCEMENTS]


SOURCES = {"MC": (lvmh_pages, lvmh_date), "STLAM": None}


def collect(company_id: str) -> list[dict]:
    if company_id == "STLAM":
        return fca_records() + stellantis_records()
    pages, parse = SOURCES[company_id]
    cache_path = raw_dir("earnings_pages") / f"{company_id}.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    session = requests.Session()
    session.headers["User-Agent"] = user_agent()
    for label, url in pages():
        if url in cache:
            continue
        resp = session.get(url, timeout=60)
        date_ = parse(resp.text, label) if resp.ok else None
        seen = url
        if not date_:  # page gone or changed: try its archived copy on the Wayback Machine
            y = int(label[:4]) + (1 if " Q4" in label else 0)
            arch = session.get(f"https://web.archive.org/web/{y}1231/{url}", timeout=90)
            if arch.ok and "web.archive.org/web/" in arch.url:
                date_ = parse(arch.text, label)
                seen = arch.url if date_ else url
        cache[url] = {"label": label, "status": resp.status_code, "date": date_, "seen": seen}
        cache_path.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        time.sleep(1.0)
    return [{"company_id": company_id, "url": url, **v} for url, v in cache.items()]


def merge_into_csv(found: list[dict]) -> tuple[int, list[str]]:
    manual = read_manual()
    checked = manual[(manual["checked_by"] != "") & (manual["checked_by"] != CHECKED_BY)]
    companies = {f["company_id"] for f in found}
    keep = manual[~manual["company_id"].isin(companies)
                  | manual.index.isin(checked.index)]
    rows, missing = [], []
    for f in found:
        if not f["date"]:
            missing.append(f"{f['company_id']} {f['label']} ({f['url']}, HTTP {f['status']})")
            continue
        rows.append({"company_id": f["company_id"], "date": f["date"],
                     "quarter": calendar_quarter(pd.Series(pd.to_datetime([f["date"]])))[0],
                     "source": "company_calendar", "checked_by": CHECKED_BY,
                     "note": f"{f['label'][5:]}; source: {f.get('seen') or f['url']}"})
    new = pd.DataFrame(rows, columns=COLUMNS)
    have = set(zip(keep["company_id"], keep["date"], strict=True))
    new = new[[(c, d) not in have for c, d in zip(new["company_id"], new["date"], strict=True)]]
    out = pd.concat([keep, new], ignore_index=True)
    out["_y"] = out["date"].str[:4].where(out["date"] != "", out["note"].str[:4])
    out = out.sort_values(["company_id", "_y", "date"]).drop(columns="_y")
    out[COLUMNS].to_csv(MANUAL_CSV, index=False, encoding="utf-8")
    return len(new), missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=list(SOURCES))
    args = parser.parse_args(argv)
    found = [r for cid in args.only for r in collect(cid)]
    added, missing = merge_into_csv(found)
    print(f"{added} dates written to {MANUAL_CSV.name}; {len(missing)} pages without a date:")
    for m in missing:
        print("  -", m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
