"""Owner: ml session. Volatility benchmark of V (user choice of 2026-12-02)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from kpr.scores import benchmark as B
from kpr.scores.export_app import build_benchmark


def _train(n=600, seed=0):
    rng = np.random.default_rng(seed)
    sigma = rng.uniform(0.005, 0.04, n)
    X = pd.DataFrame({"sigma_est": sigma, "vol_20d": sigma * 1.1,
                      "log_mcap": rng.normal(25, 1, n)})
    X.loc[X.index[:20], "sigma_est"] = np.nan  # falls back to vol_20d
    y = 1.5 * sigma * np.abs(rng.normal(0, 1, n)) + 0.002
    return X, pd.Series(y)


def test_volatility_model_is_positive_and_increasing():
    X, y = _train()
    m = B.VolatilityModel().fit(X, y)
    grid = pd.DataFrame({"sigma_est": [0.005, 0.01, 0.02, 0.04], "vol_20d": np.nan,
                         "log_mcap": 25.0})
    p = m.predict(grid)
    assert (p > 0).all() and (np.diff(p) > 0).all()
    assert m.predict(X).mean() == pytest.approx(y.mean(), rel=0.05)


def test_compare_gap_is_paired_and_zero_against_itself():
    X, y = _train()
    profiles = X.iloc[:5].reset_index(drop=True)
    key = pd.DataFrame({"person_id": list("abcde"), "company_id": list("ABCDE"), "year": 2020})
    m = B.VolatilityModel().fit(X, y)
    lam = 2.0
    v = key.assign(v_pct=100 * lam * m.predict(profiles), **{"lambda": lam})
    boot = __import__("kpr.scores.sensitivity", fromlist=["x"]).bootstrap_predict(
        m, X, y, {"p": profiles}, 20, 42)["p"]
    lam_draws = np.full(40, lam)
    v_draws = 100 * lam * boot[np.arange(40) % 20]
    prices = pd.DataFrame({"company_id": "A", "date": pd.to_datetime(["2020-01-02"]),
                           "ret": [0.01]})
    out = B.compare(v.assign(v_lo=np.nan, v_hi=np.nan), profiles, X.assign(car_abs=y),
                    [v_draws, lam_draws], 20, 42, prices)
    assert list(out.columns) == B.COLUMNS
    assert np.allclose(out["gap_pct"], 0) and np.allclose(out["gap_lo"], 0)
    assert np.allclose(out["gap_hi"], 0)  # same resamples on both sides


def test_export_refuses_a_benchmark_of_another_v():
    key = {"person_id": ["a", "b"], "company_id": ["A", "B"], "year": [2020, 2020]}
    scores = pd.DataFrame({**key, "v_pct": [5.0, 6.0], "v_lo": 4.0, "v_hi": 7.0})
    bench = pd.DataFrame({c: np.nan for c in B.COLUMNS}, index=[0, 1]).assign(**key)
    ok = build_benchmark(scores, bench.assign(v_pct=[5.0, 6.0]))
    assert list(ok.columns) == B.COLUMNS
    with pytest.raises(ValueError, match="not computed with the V"):
        build_benchmark(scores, bench.assign(v_pct=[5.0, 9.0]))
    empty = build_benchmark(scores, None)
    assert empty["bench_pct"].isna().all() and (empty["v_pct"] == scores["v_pct"]).all()


def test_summary_counts_gaps_away_from_zero():
    b = pd.DataFrame({c: 1.0 for c in B.COLUMNS}, index=range(4))
    b["vol_ann"] = [0.1, 0.2, 0.3, 0.4]
    b["v_pct"] = [1.0, 2.0, 3.0, 4.0]
    b["gap_lo"], b["gap_hi"] = [-1, 0.5, -2, -1], [1, 2, -0.5, 1]
    s = B.summary(b)
    assert s["person_years"] == 4 and s["spearman_v_volatility"] == 1.0
    assert s["gap_interval_excludes_zero"] == 2
