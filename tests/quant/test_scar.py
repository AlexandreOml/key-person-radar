"""Owner: quant session. Standardised CARs (SCAR = CAR / (sigma x sqrt n)) in Q7 and Q9."""

import numpy as np
import pandas as pd
import pytest

from kpr.build import events as E
from kpr.build import returns as R
from kpr.validation import event_study as ES
from kpr.validation import robustness as RB

FIXTURES = E.REPO_ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def tables():
    names = (*RB.TABLE_NAMES, "events")
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in names}


@pytest.fixture(scope="module")
def built(tables):
    return E.build_events(**{n: tables[n] for n in RB.TABLE_NAMES}, universe={})


def test_scar_formula():
    assert R.scar(0.03, 0.01, 9) == pytest.approx(1.0)
    out = R.scar(pd.Series([0.06, np.nan]), pd.Series([0.02, 0.02]), 3)
    assert out.iloc[0] == pytest.approx(0.06 / (0.02 * np.sqrt(3))) and np.isnan(out.iloc[1])


def test_build_keeps_the_estimation_sigma(built):
    ok = built[built["n_est"] >= 120]
    assert len(ok) and (ok["sigma"] > 0).all()


def test_with_scar_refits_the_same_sigma(tables, built):
    ev = built[built["car_0_2"].notna()]
    out = ES.with_scar(ev.drop(columns="sigma"), tables["prices"], tables["market"], universe={})
    np.testing.assert_allclose(out["sigma"], ev["sigma"].to_numpy())
    np.testing.assert_allclose(out["scar_0_2"], ev["car_0_2"] / (ev["sigma"] * np.sqrt(3)))


def test_scar_removes_the_volatility_scale():
    """A calmer stock with the same standardised shock gets the same SCAR."""
    car = pd.Series([0.06, 0.02])
    sigma = pd.Series([0.03, 0.01])  # volatile vs calm stock
    s = R.scar(car, sigma, 3)
    assert s.iloc[0] == pytest.approx(s.iloc[1])


def test_robustness_variants_carry_scar_with_their_window(tables):
    ref = RB.run_variant(tables, {}, universe={})
    wide = RB.run_variant(tables, {"returns": {"car_window": [0, 5]}}, universe={})
    for ev, n in ((ref, 3), (wide, 6)):
        ok = ev.dropna(subset=["car_0_2", "sigma"])
        np.testing.assert_allclose(ok["scar_0_2"], ok["car_0_2"] / (ok["sigma"] * np.sqrt(n)))
    score = RB.mean_abs_scar_score(ref, min_events=3)
    assert len(score) >= 3 and (score > 0).all()
    assert "mean_abs_scar" in RB.SCORES
