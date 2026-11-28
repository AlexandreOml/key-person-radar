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
