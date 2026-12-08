"""Owner: quant session. Tests of kpr.validation.case_nvidia (task Q12, dossier §11.6).

The fixtures stand in for 2026: person p_alpha at FAKE1, year 2021, scores of 2020.
"""

import json

import numpy as np
import pandas as pd
import pytest

from kpr.build import returns as R
from kpr.validation import case_nvidia as C

FIXTURES = C.E.REPO_ROOT / "tests" / "fixtures"
CASE = {"person": "p_alpha", "company": "FAKE1", "peers": ["FAKE2", "FAKE3"], "year": 2021}


@pytest.fixture(scope="module")
def fx():
    names = ("wiki_views", "prices", "market", "scores", "earnings", "headlines", "events")
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in names}


@pytest.fixture(scope="module")
def case(fx):
    return C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                      fx["earnings"], headlines=fx["headlines"], universe={}, **CASE)


def test_attention_peak_is_a_planted_shock(fx):
    peaks = C.find_attention_peaks(fx["wiki_views"], "p_alpha", 2021, top=3)
    planted = set(fx["events"].loc[fx["events"].person_id == "p_alpha", "date_utc"])
    assert peaks.index[0] in planted
    assert peaks["z_wiki"].is_monotonic_decreasing
    with pytest.raises(ValueError, match="no views"):
        C.find_attention_peaks(fx["wiki_views"], "nobody", 2021)


def test_case_cars_are_net_of_the_market(fx, case):
    car = case["cars"]["FAKE1"]
    day = pd.Timestamp(case["date"])
    stock = fx["prices"][fx["prices"].company_id == "FAKE1"].set_index("date")["ret"]
    mkt = fx["market"][fx["market"].index_id == "^GSPC"].set_index("date")["ret"]
    res = R.event_abnormal_returns(stock, mkt, day, event_window=(0, 5))
    assert car["car_0_2"] == pytest.approx(res.car(0, 2))
    assert car["car_0_5"] == pytest.approx(res.car(0, 5))
    assert car["raw_0_2"] == pytest.approx(stock.loc[day:].iloc[:3].sum())
    assert set(case["cars"]) == {"FAKE1", "FAKE2", "FAKE3"}


def test_competing_news(fx):
    d = pd.Timestamp("2020-08-04")  # FAKE1 releases on 2020-08-05
    news = C.competing_news(d, "FAKE1", "p_alpha", fx["earnings"], fx["headlines"])
    assert news["earnings_dates"] == ["2020-08-05"]
    planted = fx["headlines"].iloc[0]
    news = C.competing_news(planted.date, "FAKE1", planted.person_id, fx["earnings"],
                            fx["headlines"])
    assert planted.title in news["headlines"]


def test_model_expectation_uses_the_previous_year(fx):
    m = C.model_expectation(fx["scores"], "p_alpha", "FAKE1", 2020)
    assert m["expected_abs_car"] == pytest.approx(0.06) and m["s_minus"] == 9.0
    pos = C.model_expectation(fx["scores"], "p_alpha", "FAKE1", 2020, sign="positive")
    assert pos["expected_abs_car"] == pytest.approx(0.03)
    with pytest.raises(ValueError, match="no score"):
        C.model_expectation(fx["scores"], "p_alpha", "FAKE1", 2019)


@pytest.mark.parametrize("actual, word", [(-0.06, "consistent"), (-0.01, "overestimated"),
                                          (-0.20, "underestimated"), (np.nan, "not computable")])
def test_verdict(actual, word):
    assert C.verdict(actual, 0.06).startswith(word)


def test_run_case_and_report(case):
    assert case["date_source"].startswith("highest attention")
    assert case["model"]["year"] == 2020
    json.dumps(case)  # JSON-ready
    text = C.report(case)
    assert "| FAKE1 |" in text and "Verdict" in text and "illustration" in text


def test_hand_sourced_date_overrides_the_peak(fx):
    out = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                     fx["earnings"], universe={}, date="2021-06-14", **CASE)
    assert out["date"] == "2021-06-14" and out["date_source"].startswith("sourced by hand")


def test_main(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    args = ["--person", "p_alpha", "--company", "FAKE1", "--peers", "FAKE2", "--year", "2021"]
    assert C.main([*args, "--out-dir", str(tmp_path)]) == 0
    assert "# Case study" in capsys.readouterr().out
    assert json.loads((tmp_path / "case_nvidia.json").read_text())["company"] == "FAKE1"
    assert (tmp_path / "case_nvidia.md").exists()


def test_missing_s_scores_give_no_verdict(fx):
    """Contract #60: without S- / S+ the case reports V and says the verdict is not computable."""
    scores = fx["scores"].copy()
    scores[["s_minus_raw", "s_plus_raw", "s_minus", "s_plus"]] = np.nan
    m = C.model_expectation(scores, "p_alpha", "FAKE1", 2020)
    assert m["expected_abs_car"] is None and m["s_minus"] is None and m["v_pct"] is not None
    assert C.verdict(-0.06, None).startswith("not computable")
    assert C.verdict(-0.06, float("nan")).startswith("not computable")
    out = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], scores, fx["earnings"],
                     universe={}, **CASE)
    json.dumps(out)
    text = C.report(out)
    assert "S- not estimable yet" in text and "Expected |CAR| for a negative shock: not" in text
    assert "not computable" in out["verdict"]


# ---- hand-sourced events, references, absence window and control (Q12, 2026-12-08) ---------

CASE_ROWS = [  # stands in for config/case_nvidia_events.csv on the 2021 fixtures
    ("HX01", "2021-03-01", "17:00", "2021-03-02", "after_close", "keynote", "window_event",
     "true", "Keynote in the estimation window", "", "", "verified"),
    ("HX02", "2021-06-11", "17:00", "2021-06-14", "after_close", "press_report",
     "competing_news", "false", "Press report the evening before", "", "", "verified"),
    ("HX03", "2021-06-14", "08:00", "2021-06-14", "pre_open", "governance", "crisis", "true",
     "Resignation", "", "", "verified"),
    ("HX04", "2021-06-17", "17:00", "2021-06-18", "after_close", "earnings_call", "control",
     "false", "Earnings without the person", "", "", "verified"),
    ("HX05", "2021-06-28", "07:00", "2021-06-28", "pre_open", "governance", "crisis", "true",
     "Reinstatement", "", "", "verified"),
    ("HX06", "2021-06-06", "12:00", "2021-06-07", "non_trading_day", "governance", "crisis",
     "true", "Memo, hour unknown", "", "", "approx"),
]
RUNS = (("2021-06-14", "negative"), ("2021-06-28", "positive"), ("2021-06-06", "negative"))


@pytest.fixture(scope="module")
def case_events(tmp_path_factory):
    path = tmp_path_factory.mktemp("case") / "case_events.csv"
    pd.DataFrame(CASE_ROWS, columns=C.CASE_COLUMNS).to_csv(path, index=False)
    return C.load_case_events(path)


def test_the_real_case_file_loads():
    ev = C.load_case_events()
    assert len(ev) == 36 and ev["event_id"].is_unique
    for date, _ in C.CRISIS_RUNS:
        assert C.crisis_row(ev, date) is not None
    assert C.crisis_row(ev, "2026-11-08")["date_confidence"] == "approx"
    assert C.crisis_row(ev, "2026-11-12")["event_id"] == "HC029"
    assert ev.loc[ev.event_id == "HC030", "role"].item() == "control"
    assert not ev.loc[ev.role == "competing_news", "speaker_is_huang"].any()


def test_load_case_events_rejects_bad_rows(tmp_path):
    rows = [list(r) for r in CASE_ROWS]
    rows[0][6] = "rumour"
    path = tmp_path / "bad.csv"
    pd.DataFrame(rows, columns=C.CASE_COLUMNS).to_csv(path, index=False)
    with pytest.raises(ValueError, match="unknown role"):
        C.load_case_events(path)
    rows = [list(r) for r in CASE_ROWS]
    rows[0][3] = "2021-02-20"  # J0 before the news
    pd.DataFrame(rows, columns=C.CASE_COLUMNS).to_csv(path, index=False)
    with pytest.raises(ValueError, match="j0"):
        C.load_case_events(path)


def test_case_events_near_lists_the_window_and_flags_the_estimation(case_events):
    sessions = pd.bdate_range("2020-01-01", "2021-12-31")
    near = C.case_events_near(case_events, pd.Timestamp("2021-06-14"), sessions,
                              exclude="HX03")
    ids = {r["event_id"]: r["k"] for r in near["in_window"]}
    assert ids == {"HX02": 0, "HX04": 4}  # same reaction day, and k = 4 (2021-06-18)
    assert [r["event_id"] for r in near["in_estimation_window"]] == ["HX01"]
    assert near["in_estimation_window"][0]["k"] < -30
    assert "HX03" not in ids and "HX05" not in ids  # self; k = 10, outside [0, 5]


def test_benchmark_returns(fx):
    refs = C.benchmark_returns(fx["prices"], fx["market"], ["^GSPC", "^STOXX", "QQQ"],
                               ["FAKE2", "FAKE3"])
    assert set(refs) == {"^GSPC", "^STOXX", "peers"}  # QQQ missing: skipped
    wide = fx["prices"].pivot(index="date", columns="company_id", values="ret")
    expect = wide[["FAKE2", "FAKE3"]].dropna().mean(axis=1)
    pd.testing.assert_series_equal(refs["peers"], expect, check_names=False)


def test_benchmark_cars_match_the_main_market_model(fx, case):
    refs = C.benchmark_returns(fx["prices"], fx["market"], ["^GSPC", "^STOXX"], ["FAKE2"])
    stock = fx["prices"][fx["prices"].company_id == "FAKE1"].set_index("date")["ret"]
    j0 = pd.Timestamp(case["j0"])
    out = C.benchmark_cars(stock, refs, j0, pd.DatetimeIndex(stock.index), C.E.load_params())
    assert out["^GSPC"]["car_0_2"] == pytest.approx(case["cars"]["FAKE1"]["car_0_2"])
    assert out["^STOXX"]["car_0_2"] != pytest.approx(out["^GSPC"]["car_0_2"])
    assert set(out) == {"^GSPC", "^STOXX", "peers"}


def test_span_car_and_day_ars(fx):
    stock = fx["prices"][fx["prices"].company_id == "FAKE1"].set_index("date")["ret"]
    mkt = fx["market"][fx["market"].index_id == "^GSPC"].set_index("date")["ret"]
    sessions, params = pd.DatetimeIndex(stock.index), C.E.load_params()
    span = C.span_car(stock, mkt, "2021-06-05", "2021-06-18", sessions, params)
    res = R.event_abnormal_returns(stock, mkt, pd.Timestamp("2021-06-07"), sessions=sessions,
                                   event_window=(0, 9))
    assert span["start"] == "2021-06-07" and span["end"] == "2021-06-18"
    assert span["n_sessions"] == 10 and span["car"] == pytest.approx(res.car(0, 9))
    ctl = C.day_ars(stock, mkt, "2021-06-17", sessions, params)
    assert ctl["days"] == ["2021-06-17", "2021-06-18"]
    res = R.event_abnormal_returns(stock, mkt, pd.Timestamp("2021-06-17"), sessions=sessions,
                                   event_window=(0, 1))
    assert ctl["ar"] == pytest.approx(res.frame["ar"].tolist())
    assert ctl["car"] == pytest.approx(sum(ctl["ar"]))


def test_crisis_row_sets_j0_and_flags_an_approximate_date(fx, case_events):
    out = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                     fx["earnings"], universe={}, date="2021-06-06", case_events=case_events,
                     benchmarks=["^GSPC"], **CASE)
    assert out["date"] == "2021-06-06" and out["j0"] == "2021-06-07"
    assert out["approximate_date"] and out["case_event_id"] == "HX06"
    assert "approximate date" in out["date_source"]
    assert "**Approximate date** (HX06)" in C.report(out)
    resign = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                        fx["earnings"], universe={}, date="2021-06-14",
                        case_events=case_events, benchmarks=["^GSPC"], **CASE)
    assert not resign["approximate_date"]
    assert [r["event_id"] for r in resign["news"]["case_events"]["in_window"]] == [
        "HX02", "HX04"]


def test_run_crisis_and_report(fx, case_events):
    out = C.run_crisis(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                       fx["earnings"], case_events, runs=RUNS,
                       absence=("2021-06-07", "2021-06-25"), control_day="2021-06-17",
                       universe={}, benchmarks=["^GSPC", "^STOXX"], **CASE)
    json.dumps(out)
    assert [r["date"] for r in out["runs"]] == [d for d, _ in RUNS]
    assert [r["sign"] for r in out["runs"]] == ["negative", "positive", "negative"]
    assert out["date"] == "2021-06-14" and out["cars"]["FAKE1"]  # top level = first run
    assert set(out["windows"]["absence"]) == {"^GSPC", "^STOXX", "peers"}
    assert out["windows"]["absence"]["^GSPC"]["n_sessions"] == 15
    assert out["windows"]["control"]["peers"]["days"] == ["2021-06-17", "2021-06-18"]
    text = C.crisis_report(out)
    for part in ("Absence window", "Control: earnings of 2021-06-17", "against other refer",
                 "Hand-sourced events with J0 in [0, 5]", "Approximate date"):
        assert part in text, part


def test_a_test_period_score_waits_for_the_m12_go(fx):
    """Fixture splits: test from 2024. Move it onto 2020 so the 2020 score is a test score."""
    params = C.E.load_params({"splits": {"train": ["2015-01-01", "2018-12-31"],
                                         "validation": ["2019-01-01", "2019-12-31"],
                                         "test": ["2020-01-01", "2021-12-31"]}})
    orig = C.E.load_params
    try:
        C.E.load_params = lambda *a, **k: params
        out = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                         fx["earnings"], universe={}, date="2021-06-14", **CASE)
        assert out["verdict"].startswith("not computed before the go") and out["model"][
            "v_pct"] is None
        go = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"],
                        fx["earnings"], universe={}, date="2021-06-14",
                        allow_test_scores=True, **CASE)
        assert go["model"]["v_pct"] is not None
    finally:
        C.E.load_params = orig


def test_case_index_overrides_the_universe_index(fx):
    days = pd.Timestamp("2021-06-14")
    usual = C.case_cars(fx["prices"], fx["market"], ["FAKE1"], days, universe={})
    stoxx = C.case_cars(fx["prices"], fx["market"], ["FAKE1"], days, universe={},
                        index_id="^STOXX")
    missing = C.case_cars(fx["prices"], fx["market"], ["FAKE1"], days, universe={},
                          index_id="^SPXEW")
    assert usual.loc["FAKE1", "index_id"] == "^GSPC" == missing.loc["FAKE1", "index_id"]
    assert stoxx.loc["FAKE1", "index_id"] == "^STOXX"
    assert stoxx.loc["FAKE1", "car_0_2"] != pytest.approx(usual.loc["FAKE1", "car_0_2"])


def test_no_previous_year_score_gives_no_verdict(fx):
    out = C.run_case(fx["wiki_views"], fx["prices"], fx["market"], fx["scores"].iloc[0:0],
                     fx["earnings"], universe={}, date="2021-06-14", **CASE)
    assert out["verdict"].startswith("not computable: no score")
    assert out["model"]["expected_abs_car"] is None and out["cars"]["FAKE1"]


def test_main_with_a_date_writes_its_own_file(monkeypatch, tmp_path, case_events):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    path = tmp_path / "case_events.csv"
    pd.DataFrame(CASE_ROWS, columns=C.CASE_COLUMNS).to_csv(path, index=False)
    args = ["--person", "p_alpha", "--company", "FAKE1", "--peers", "FAKE2", "--year", "2021",
            "--date", "2021-06-14", "--case-events", str(path), "--out-dir", str(tmp_path)]
    assert C.main(args) == 0
    case = json.loads((tmp_path / "case_nvidia_2021-06-14.json").read_text())
    assert case["case_event_id"] == "HX03" and not (tmp_path / "case_nvidia.json").exists()
