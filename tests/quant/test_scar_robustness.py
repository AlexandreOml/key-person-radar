"""Owner: quant session. Tests of kpr.validation.scar_robustness (dossier §11.3, §11.4)."""

import numpy as np
import pandas as pd
import pytest

from kpr.build import events as E
from kpr.validation import event_study as ES
from kpr.validation import robustness as RB
from kpr.validation import scar_robustness as S

FIXTURES = E.REPO_ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def tables():
    names = (*RB.TABLE_NAMES, "events")
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in names}


def _events(gaps: dict[str, float], n: int = 30, seed: int = 0) -> pd.DataFrame:
    """Synthetic SCARs: |x| has mean about 0.8 + gap for each company."""
    rng = np.random.default_rng(seed)
    rows = []
    for cid, g in gaps.items():
        x = rng.choice([-1, 1], n) * (0.8 + g + rng.normal(0, 0.05, n))
        rows.append(pd.DataFrame({"company_id": cid, "scar_0_2": x}))
    return pd.concat(rows, ignore_index=True)


def test_add_scars_matches_with_scar(tables):
    built = E.build_events(**{n: tables[n] for n in RB.TABLE_NAMES}, universe={})
    ev = built[built["car_0_2"].notna()].drop(columns="sigma")
    out = S.add_scars(ev, tables["prices"], tables["market"], universe={})
    ref = ES.with_scar(ev, tables["prices"], tables["market"], universe={})
    ok = (out["n_est"] >= 120).to_numpy()
    assert ok.any() and out.loc[~ok, ["car_0_2", "scar_0_2"]].isna().all().all()
    np.testing.assert_allclose(out["scar_0_2"][ok], ref["scar_0_2"][ok])
    np.testing.assert_allclose(out["car_0_1"][ok], ev["car_0_1"].to_numpy()[ok])
    np.testing.assert_allclose(out["scar_0_5"], out["car_0_5"] / (out["sigma"] * np.sqrt(6)))


def test_company_table_pairs_companies_on_both_sides():
    real = _events({"A": 0.2, "B": 0.2, "C": 0.2})
    placebo = _events({"A": 0.0, "B": 0.0}, seed=1)
    t = S.company_table(real, placebo, "scar_0_2")
    assert list(t.index) == ["A", "B"]
    assert t["gap"].to_numpy() == pytest.approx([0.2, 0.2], abs=0.05)


def test_bootstrap_finds_a_planted_gap_and_no_gap():
    companies = [f"C{i}" for i in range(30)]
    real = _events(dict.fromkeys(companies, 0.15))
    placebo = _events(dict.fromkeys(companies, 0.0), seed=1)
    row = S.compare(real, placebo, "scar_0_2", n_boot=2000)
    assert row["gap_lo"] > 0 and row["gap_lo"] < 0.15 < row["gap_hi"]
    assert row["pooled_gap_lo"] > 0 and row["p_wilcoxon"] < 0.01
    assert row["p_wilcoxon_greater"] < row["p_wilcoxon"]
    same = S.compare(real, real.copy(), "scar_0_2", n_boot=2000)
    assert same["gap"] == pytest.approx(0) and same["gap_lo"] <= 0 <= same["gap_hi"]


def test_bootstrap_is_reproducible():
    t = S.company_table(_events({"A": 0.1, "B": 0.0, "C": 0.3}),
                        _events({"A": 0.0, "B": 0.0, "C": 0.0}, seed=2), "scar_0_2")
    assert S.cluster_bootstrap(t, 500, seed=3) == S.cluster_bootstrap(t, 500, seed=3)


def test_open_placebos_drop_the_test_period():
    params = E.load_params()
    pl = pd.DataFrame({"placebo": "random_dates", "event_id": ["a", "b", "c", "d"],
                       "date_utc": pd.to_datetime(["2020-05-04", "2023-12-27", "2024-02-01",
                                                   "2019-03-01"]),
                       "j0": pd.to_datetime(["2020-05-04", "2023-12-27", "2024-02-01", None])})
    assert list(S.open_placebos(pl, params)["event_id"]) == ["a", "d"]


def test_main_on_fixtures(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    assert S.main(["--n-boot", "200"]) == 0
    assert "random_dates" in capsys.readouterr().out
    assert S.main(["--n-boot", "200", "--out-dir", str(tmp_path)]) == 0
    summary = pd.read_csv(tmp_path / "scar_robustness.csv")
    assert list(summary.columns) == S.SUMMARY_COLUMNS
    assert set(summary["window"]) == {"[0,1]", "[0,2]", "[0,5]"}
    assert (tmp_path / "scar_robustness_companies.csv").exists()
