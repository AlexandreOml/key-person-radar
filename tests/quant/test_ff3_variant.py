"""Owner: quant session. Fama-French 3 robustness variant from the `ff_factors` table
(task Q9, dossier §7.5 and §11.4; table produced by the data session, task D14)."""

import numpy as np
import pandas as pd
import pytest

from kpr.build import events as E
from kpr.build import returns as R
from kpr.validation import robustness as RB

FIXTURES = E.REPO_ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def tables():
    names = (*RB.TABLE_NAMES, "ff_factors")
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in names}


def test_factors_follow_the_region(tables):
    ff = tables["ff_factors"]
    regions = {"A": "US", "B": "EU", "C": None}
    factors_for = R.ff3_factors_for(ff, regions.get)
    us = factors_for("A")
    assert list(us.columns) == list(R.FF3_COLUMNS) and us.index.is_monotonic_increasing
    expected = ff[ff.region == "EU"].set_index("date")["mkt_rf"]
    pd.testing.assert_series_equal(factors_for("B")["mkt_rf"], expected, check_names=False)
    with pytest.raises(KeyError, match="region None"):
        factors_for("C")


def test_region_from_universe_else_from_the_index(tables):
    universe = {"EUCO": E.Company("EUCO", "XPAR", "^STOXX", "EU")}
    markets = E.Markets(tables["prices"], tables["market"], universe)
    assert markets.region_of("EUCO") == "EU"
    # Fixture companies are not in universe.yaml: region of the index guessed from returns.
    for cid in tables["prices"].company_id.unique():
        assert markets.region_of(cid) == R.INDEX_REGION[markets.index_of(cid)]


def test_build_events_uses_the_factors_of_the_company_region(tables):
    params = E.load_params({"returns": {"model": "ff3"}})
    ev = E.build_events(**{n: tables[n] for n in RB.TABLE_NAMES}, universe={}, params=params,
                        ff_factors=tables["ff_factors"])
    ok = ev[ev.car_0_2.notna()]
    assert len(ok) > 10
    e = ok.iloc[len(ok) // 2]
    markets = E.Markets(tables["prices"], tables["market"], {})
    ff = tables["ff_factors"]
    factors = ff[ff.region == markets.region_of(e.company_id)].set_index("date")
    p = tables["prices"]
    stock = p[p.company_id == e.company_id].set_index("date")["ret"]
    mkt = markets.index_ret(markets.index_of(e.company_id))
    res = R.event_abnormal_returns(stock, mkt, e.j0, sessions=markets.sessions(e.company_id),
                                   model="ff3", factors=factors, event_window=(-5, 5))
    assert e.car_0_2 == pytest.approx(res.car(0, 2))
    assert np.isnan(e.beta)  # the market beta is not defined for ff3


def test_a_company_without_factors_gets_no_car(tables):
    params = E.load_params({"returns": {"model": "ff3"}})
    us_only = tables["ff_factors"][tables["ff_factors"].region == "US"]
    ev = E.build_events(**{n: tables[n] for n in RB.TABLE_NAMES}, universe={}, params=params,
                        ff_factors=us_only)
    markets = E.Markets(tables["prices"], tables["market"], {})
    eu = ev.company_id.map(markets.region_of) == "EU"
    assert eu.any() and ev.loc[eu, "car_0_2"].isna().all()
    assert ev.loc[eu, "excluded"].all()  # no estimation possible: short_history
    assert ev.loc[~eu, "car_0_2"].notna().any()


def test_run_all_includes_ff3_when_the_table_exists(tables):
    variants = {k: v for k, v in RB.default_variants().items() if k in ("reference", "ff3")}
    table, matrix = RB.run_all(tables, variants=variants, universe={},
                               score_fn=lambda ev: RB.sensitivity_score(ev, min_events=3))
    assert table.loc["ff3", "note"] == ""
    assert "ff3" in matrix.columns and table.loc["ff3", "n_common"] > 2
    assert np.isfinite(table.loc["ff3", "spearman"])


def test_main_runs_ff3_on_fixtures(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    assert RB.main(["--only", "ff3", "--out-dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "ff3" in out and "skipped" not in out
    assert "ff3" in pd.read_csv(tmp_path / "robustness_scores.csv").columns
