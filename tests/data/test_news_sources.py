"""Owner: data session. News counts without BigQuery: FNSPID + GDELT DOC API (task D8)."""

import numpy as np
import pandas as pd

from kpr.collect.fnspid import daily_counts
from kpr.collect.gdelt import build_daily, combine_sources, doc_query
from kpr.schemas import validate


def test_doc_query_uses_exact_phrases_of_full_names():
    assert doc_query(["tim cook"]) == '"tim cook"'
    q = doc_query(["jensen huang", "jen-hsun huang", "jen-hsun jensen huang", "x y z w"])
    assert q.startswith('("') and q.count(" OR ") == 2
    assert doc_query(["cook"]) == ""


def test_fnspid_daily_counts_match_aliases_per_utc_day():
    sub = pd.DataFrame({
        "title": ["Tim Cook unveils iPhone", "TIM COOK interview", "Apple beats",
                  "Jensen Huang talk"],
        "date_utc": pd.to_datetime(["2020-01-02 10:00", "2020-01-02 22:00", "2020-01-02 09:00",
                                    "2020-01-03 01:00"]),
    })
    persons = [{"person_id": "tim_cook", "aliases": ["tim cook"]},
               {"person_id": "jensen_huang", "aliases": ["jensen huang"]}]
    c = daily_counts(sub, persons).set_index("person_id")
    assert c.loc["tim_cook", "n_articles"] == 2
    assert c.loc["jensen_huang", "date"] == pd.Timestamp("2020-01-03")


def test_sources_switch_at_doc_start_and_build_a_valid_table():
    fn = pd.DataFrame({"person_id": "a", "date": pd.to_datetime(["2023-12-30", "2024-01-02"]),
                       "n_articles": [4, 99]})
    doc = pd.DataFrame({"person_id": "a", "date": pd.to_datetime(["2023-12-30", "2024-01-02"]),
                        "n_articles": [500, 7], "tone_mean": [-1.0, -2.5]})
    raw = combine_sources(fn, doc, "2024-01-01")
    daily = build_daily(raw, ["a"], "2023-12-30", "2024-01-02", 3)
    validate(daily, "gdelt_daily")
    d = daily.set_index("date")
    assert d.loc["2023-12-30", "n_articles"] == 4 and np.isnan(d.loc["2023-12-30", "tone_mean"])
    assert d.loc["2024-01-02", "n_articles"] == 7 and d.loc["2024-01-02", "tone_mean"] == -2.5
    assert d.loc["2023-12-31", "n_articles"] == 0


class _Refusing:
    def __init__(self):
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        self.calls += 1

        class R:
            status_code = 429
            text = "Please limit requests"
            url = "x"
        return R()


def test_doc_api_stops_cleanly_after_repeated_refusals(monkeypatch):
    import pytest

    import kpr.collect.gdelt as g

    monkeypatch.setattr(g, "DOC_PAUSE", 0)
    monkeypatch.setattr(g, "DOC_WAIT_429", 0)
    monkeypatch.setattr(g, "raw_dir", lambda source: __import__("pathlib").Path(
        __import__("tempfile").mkdtemp()))
    session = _Refusing()
    with pytest.raises(g.DocApiBlocked):
        g.fetch_doc_year(session, "p", '"a b"', "timelinevolraw", 2017)
    assert session.calls == g.DOC_RETRIES


class _TimingOut:
    def __init__(self):
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        import requests

        self.calls += 1
        raise requests.exceptions.ConnectTimeout("connect timeout")


def test_doc_api_treats_network_errors_as_refusals(monkeypatch):
    import pytest

    import kpr.collect.gdelt as g

    monkeypatch.setattr(g, "DOC_PAUSE", 0)
    monkeypatch.setattr(g, "DOC_WAIT_429", 0)
    monkeypatch.setattr(g, "raw_dir", lambda source: __import__("pathlib").Path(
        __import__("tempfile").mkdtemp()))
    session = _TimingOut()
    with pytest.raises(g.DocApiBlocked):
        g.fetch_doc_year(session, "p", '"a b"', "timelinevolraw", 2017)
    assert session.calls == g.DOC_RETRIES
