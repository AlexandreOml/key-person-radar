"""Owner: quant session. H3 / H4 on V, the volatility benchmark and the gap (QR4)."""

import numpy as np
import pandas as pd
import pytest

from kpr.validation import benchmark_tests as B

FIXTURES = B.E.REPO_ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def mandates():
    return pd.read_parquet(FIXTURES / "mandates.parquet")


def _bench(n_persons=12, years=(2018, 2019, 2020), seed=0):
    """V = volatility-driven benchmark + noise, founders on the volatile companies."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_persons):
        vol = 0.15 + 0.05 * i
        for y in years:
            bench = 20 * vol + rng.normal(0, 0.1)
            v = bench + rng.normal(0, 0.3)
            rows.append({"person_id": f"p{i}", "company_id": f"C{i}", "year": y,
                         "v_pct": v, "v_lo": v - 1, "v_hi": v + 1, "vol_ann": vol,
                         "bench_pct": bench, "bench_lo": bench - 1, "bench_hi": bench + 1,
                         "gap_pct": v - bench, "gap_lo": v - bench - 1, "gap_hi": v - bench + 1,
                         "bench_size_pct": bench, "bench_size_lo": bench - 1,
                         "bench_size_hi": bench + 1, "gap_size_pct": v - bench,
                         "gap_size_lo": v - bench - 1, "gap_size_hi": v - bench + 1})
    df = pd.DataFrame(rows)
    m = pd.DataFrame({"person_id": [f"p{i}" for i in range(n_persons)],
                      "company_id": [f"C{i}" for i in range(n_persons)],
                      "role": "CEO", "founder": [i >= n_persons // 2 for i in range(n_persons)],
                      "start": pd.Timestamp("2010-01-01"), "end": pd.NaT})
    groups = {f"C{i}": ("media" if i % 3 else "control") for i in range(n_persons)}
    return df, m, groups


def test_own_lambda_rescales_benchmark_and_gap():
    df, _, _ = _bench()
    out = B.add_own_lambda(df, own={"bench": 6.0, "bench_size": 3.0}, lambda_v=3.0)
    np.testing.assert_allclose(out["bench_own_pct"], 2 * df["bench_pct"])
    np.testing.assert_allclose(out["gap_own_pct"], df["v_pct"] - 2 * df["bench_pct"])
    np.testing.assert_allclose(out["gap_size_own_pct"], df["v_pct"] - df["bench_size_pct"])


def test_test_period_is_refused():
    df, _, _ = _bench(years=(2023, 2024))
    with pytest.raises(ValueError, match="test period"):
        B.open_years_only(df)


def test_volatility_control_removes_a_founder_gap_that_is_only_volatility():
    df, m, groups = _bench()
    out = B.h3_controlled(B.add_own_lambda(df), m, groups)
    raw = out.loc[("v_pct", "none")]
    ctl = out.loc[("v_pct", "volatility")]
    assert raw["p_founder"] < 0.05  # founders sit on the volatile companies
    assert ctl["p_founder"] > 0.05 and ctl["p_vol_rank"] < 0.05


def test_run_all_tables(mandates):
    df, m, groups = _bench()
    res = B.run_all(df, m, groups)
    assert set(res) == {"gaps", "h3", "h3_controlled", "h4"}
    assert set(B.COLUMNS) <= set(res["h4"].index)
    g = res["gaps"].loc["gap_pct"]
    assert g["n"] == len(df) and g["n_ci_above_0"] + g["n_ci_below_0"] <= len(df)
    assert np.isnan(res["gaps"].loc["gap_own_pct", "n_ci_above_0"])  # no paired draws
    h3 = res["h3"].xs("gap_pct", level="score")
    assert list(h3.index) == ["founders_vs_others", "media_vs_control"]


def test_main_with_a_benchmark_file(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    df, _, _ = _bench()
    path = tmp_path / "bench.parquet"
    df.to_parquet(path, index=False)
    assert B.main(["--benchmark", str(path), "--out-dir", str(tmp_path)]) == 0
    assert "h3_controlled" in capsys.readouterr().out
    assert (tmp_path / "benchmark_h4.csv").exists()
