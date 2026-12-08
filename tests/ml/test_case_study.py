"""Nvidia 2026 case page: builder (kpr.scores.case_study) and page helpers (app/case_view)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from kpr.scores import case_study as CS
from kpr.validation import case_nvidia as C

APP_DIR = Path(__file__).resolve().parents[2] / "app"
sys.path.insert(0, str(APP_DIR))

import case_view as V  # noqa: E402
import common  # noqa: E402

UNIVERSE: dict = {}  # no exchange calendar: the sessions are the price dates
EVENTS = pd.DataFrame({
    "event_id": ["E1", "E2", "E3", "E4", "E5"],
    "date_et": pd.to_datetime(["2026-11-04", "2026-11-04", "2026-11-12", "2026-11-18",
                               "2025-06-02"]),
    "time_et": ["08:00", "16:30", "17:00", "09:00", "12:00"],
    "j0": pd.to_datetime(["2026-11-04", "2026-11-05", "2026-11-13", "2026-11-18",
                          "2025-06-02"]),
    "timing": ["pre_open", "after_close", "after_close", "pre_open", "intraday"],
    "kind": ["governance", "press_report", "earnings_call", "governance", "keynote"],
    "role": ["crisis", "competing_news", "control", "crisis", "window_event"],
    "speaker_is_huang": [True, False, False, True, True],
    "event": ["Resigns", "Press report", "Earnings without him", "Returns", "Keynote"],
    "summary": ["s1", "s2", "s3", "s4", "s5"],
    "source_url": ["https://a", "", "https://c", "https://d", ""],
    "date_confidence": ["verified", "verified", "verified", "approx", "verified"],
})


@pytest.fixture(scope="module")
def market_data():
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2025-06-02", "2026-12-07")
    m = rng.normal(0, 0.01, len(dates))
    stock = 0.0005 + 1.2 * m + rng.normal(0, 0.01, len(dates))
    stock[dates.get_loc(pd.Timestamp("2026-11-05"))] = -0.08  # shock day
    prices = pd.DataFrame({"company_id": "NVDA", "date": dates, "ret": stock,
                           "close_adj": 100 * np.exp(np.cumsum(stock)), "volume": 1.0,
                           "shares_out": 1.0})
    market = pd.DataFrame({"index_id": "^SPXEW", "date": dates, "ret": m, "close": 1.0})
    return prices, market


@pytest.fixture(scope="module")
def case(market_data):
    prices, market = market_data
    return CS.build_case_study(EVENTS, prices, market, universe=UNIVERSE)


def test_timeline_keeps_the_crisis_roles_of_the_period_only(case):
    assert [e["event_id"] for e in case["events"]] == ["E1", "E2", "E3", "E4"]
    assert {e["role"] for e in case["events"]} == set(CS.TIMELINE_ROLES)
    assert all(p["date"] >= "2026-11-01" for p in case["prices"])  # no study-period row
    assert case["prices"][-1]["date"] == "2026-12-07"
    json.dumps(case, allow_nan=False)  # valid JSON: no NaN


def test_each_date_gets_quants_abnormal_return(case, market_data):
    prices, market = market_data
    stock = prices.set_index("date")["ret"]
    bench = market.set_index("date")["ret"]
    sessions = pd.DatetimeIndex(prices["date"])
    params = C.E.load_params()
    e2 = next(e for e in case["events"] if e["event_id"] == "E2")
    expected = C.day_ars(stock, bench, "2026-11-05", sessions, params, n=1)
    assert e2["session"] == "2026-11-05"
    assert e2["ar"] == pytest.approx(expected["ar"][0])
    assert e2["raw"] == pytest.approx(-0.08)
    assert e2["ar"] < -0.05
    assert case["reference"] == "^SPXEW"
    assert case["absence"]["start"] == C.ABSENCE_WINDOW[0]


def test_no_score_before_m12_and_quants_none_is_accepted(market_data):
    prices, market = market_data
    quant = {"model": {"expected_abs_car": None}, "verdict": None}
    built = CS.build_case_study(EVENTS, prices, market, quant_case=quant, universe=UNIVERSE)
    assert built["expected_abs_car"] is None and built["verdict"] == CS.NO_VERDICT


def test_events_on_the_same_reaction_day_are_flagged(market_data):
    prices, market = market_data
    events = EVENTS.copy()
    events.loc[events["event_id"] == "E1", "j0"] = pd.Timestamp("2026-11-05")
    built = CS.build_case_study(events, prices, market, universe=UNIVERSE)
    by_id = {e["event_id"]: e for e in built["events"]}
    assert by_id["E1"]["same_day_as"] == ["E2"] and by_id["E2"]["same_day_as"] == ["E1"]
    assert by_id["E1"]["ar"] == by_id["E2"]["ar"]


def test_page_helpers(case):
    assert V.is_timeline_case(case) and not V.is_timeline_case({"title": "old demo case"})
    cards = V.highlights(case)
    assert [c[0] for c in cards][1:] == ["Largest one-day drop", "Largest one-day rise"]
    assert "Press report" in cards[1][2]
    fig = V.timeline_figure(case)
    lanes = [t.name for t in fig.data if t.yaxis == "y"]
    assert lanes == [V.ROLES[r][0] for r in ("crisis", "control", "competing_news")]
    table = V.events_table(case)
    assert len(table) == 4 and table["Source"].isna().sum() == 1
    assert V.fmt_pct(-0.0375) == "\u22123.8%" and V.fmt_pct(None) == "n/a"


def test_published_case_is_the_real_timeline_outside_the_study_period():
    case = common.load_case_study()
    if case is None:
        pytest.skip("no case_study.json in app/data")
    assert V.is_timeline_case(case) and case["demo"] is False
    assert {e["role"] for e in case["events"]} <= set(CS.TIMELINE_ROLES)
    dates = [p["date"] for p in case["prices"]] + [e["j0"] for e in case["events"]]
    assert min(dates) >= "2026-01-01"  # nothing from 2014-2025, the test years included


def test_case_page_says_it_is_an_illustration():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP_DIR / "pages" / "6_Case_study_Nvidia_2026.py"),
                           default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    if common.load_case_study() is not None:
        assert any(V.ILLUSTRATION in w.value for w in at.warning)
        assert len(at.dataframe) == 1
