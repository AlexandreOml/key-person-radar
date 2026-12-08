"""Owner: data session. Parsing of official financial-calendar pages (D9 follow-up)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "data_earnings_eu", Path(__file__).resolve().parents[2] / "scripts" / "data_earnings_eu.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_lvmh_date_reads_the_single_date_of_the_right_year():
    html = "<p>07.24.2019</p><span>copyright 01.01.2026</span>"
    assert mod.lvmh_date(html, "2019 Q2 release") == "2019-07-24"
    # full-year results of 2018 come out in 2019
    assert mod.lvmh_date("<p>01.29.2019</p>", "2018 Q4 release") == "2019-01-29"
    assert mod.lvmh_date("<p>01.29.2019</p><p>02.01.2019</p>", "2018 Q4 release") is None


def test_fca_records_carry_their_source_url():
    recs = mod.fca_records()
    assert all(r["date"] in r["url"] or r["url"].endswith(".pdf") for r in recs)
    assert {r["company_id"] for r in recs} == {"STLAM"}


def test_kering_has_every_release_2014_2025_with_a_source():
    import pandas as pd

    recs = mod.kering_records()
    dates = pd.to_datetime([r["date"] for r in recs])
    assert dates.is_monotonic_increasing and dates.is_unique
    per_year = pd.Series(dates.year).value_counts().sort_index()
    assert per_year.index.tolist() == list(range(2014, 2026))
    # FY, Q1, H1, Q3 every year; 2024 also has the preliminary Q1 revenue of 2024-03-19
    assert per_year.drop(2024).eq(4).all() and per_year[2024] == 5
    assert all(r["url"].startswith("https://") and r["label"][:4] == r["date"][:4]
               for r in recs)
