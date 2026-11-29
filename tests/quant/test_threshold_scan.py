"""Owner: quant session. Relaxed detection thresholds (kpr.validation.threshold_scan)."""

import pandas as pd
import pytest

from kpr.build import events as E
from kpr.validation import final_numbers as F
from kpr.validation import threshold_scan as T

FIXTURES = E.REPO_ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def tables():
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in T.TABLE_NAMES}


def test_null_thresholds_drop_the_news_conditions():
    panel = pd.DataFrame({
        "person_id": ["p"] * 4, "company_id": ["C"] * 4,
        "date": pd.to_datetime(["2020-01-02", "2020-02-03", "2020-03-02", "2020-04-01"]),
        "z_wiki": [4.0, 4.0, 4.0, 1.0], "z_news": [3.0, 1.0, float("nan"), 3.0],
        "n_articles": [3, 1, 0, 5], "tone_rel": float("nan"),
    })

    def days(**sh):
        return list(E.detect_shocks(panel, E.load_params({"shocks": sh})).date_utc.dt.month)

    assert days() == [1, 2, 3]  # defaults: attention-only
    assert days(z_news_min=2.0, min_articles=3) == [1]  # news-confirmed variant
    assert days(z_news_min=2.0) == [1]
    assert days(z_news_min=None, min_articles=1) == [1, 2]
    assert days(z_news_min=None, min_articles=None) == [1, 2, 3]


def test_scan_counts(tables):
    variants = {k: T.VARIANTS[k] for k in ("attention_only", "news_confirmed")}
    table = T.scan(tables, variants=variants, universe={}, regions={})
    ev = E.finalize(E.build_events(**tables, universe={}), T.ne.load_candidates())
    ref = F.funnel(ev)
    assert table.loc["attention_only", "n_shocks_raw"] == ref["n_shocks_raw"]
    assert table.loc["attention_only", "n_events_usable"] == ref["n_events_usable"]
    shocks = table["n_shocks_raw"]
    assert shocks["attention_only"] >= shocks["news_confirmed"]
    removed = table.filter(like="n_removed_").sum(axis=1)
    assert (removed + table["n_events_usable"] == table["n_shocks_raw"]).all()
    assert (table.n_peak_days >= table.n_shocks_raw).all()
    splits = table[["n_train", "n_validation", "n_test", "n_reserved"]].sum(axis=1)
    assert (splits == table["n_events_usable"]).all()


def test_main_on_fixtures(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    out = tmp_path / "scan.csv"
    assert T.main(["--out", str(out)]) == 0
    assert "news_confirmed" in capsys.readouterr().out
    assert list(pd.read_csv(out, index_col=0).index) == list(T.VARIANTS)
