"""Owner: ml session. Standardised abnormal returns for V (task MR3)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from kpr.models import targets as T
from kpr.models.cv import add_targets
from kpr.scores.value import departure_value

INDEX_OF = {"FAKE1": "^GSPC", "FAKE2": "^GSPC", "FAKE3": "^STOXX"}


@pytest.fixture(scope="module")
def tables():
    mp = pytest.MonkeyPatch()
    mp.setenv("KPR_USE_FIXTURES", "1")
    from kpr.utils.io import read_table

    out = {n: read_table(n) for n in ("events", "prices", "market")}
    mp.undo()
    return out


def test_standardise_by_hand_and_fallback():
    car = pd.Series([0.03, -0.06, 0.02])
    sigma = pd.Series([0.01, np.nan, 0.0])
    vol = pd.Series([0.02, 0.02, 0.01])
    scar, n_fallback = T.standardise(car, sigma, vol)
    assert scar.iloc[0] == pytest.approx(0.03 / (0.01 * np.sqrt(3)))
    assert scar.iloc[1] == pytest.approx(-0.06 / (0.02 * np.sqrt(3)))  # vol_20d fallback
    assert scar.iloc[2] == pytest.approx(0.02 / (0.01 * np.sqrt(3)))  # zero sigma: fallback
    assert n_fallback == 2


def test_event_sigma_matches_the_quant_market_model(tables):
    from kpr.build import returns as R
    from kpr.build.events import Markets

    ev = tables["events"]
    sigma = T.event_sigma(ev, tables["prices"], tables["market"], INDEX_OF)
    assert sigma.index.tolist() == ev["event_id"].tolist()
    markets = Markets(tables["prices"], tables["market"])
    ref = R.compute_cars(ev[["event_id", "company_id", "j0"]], tables["prices"],
                         tables["market"], INDEX_OF, windows={"car_0_2": (0, 2)},
                         estimation_window=(-250, -30), sessions_for=markets.sessions)
    np.testing.assert_allclose(sigma.to_numpy(), ref["sigma"].to_numpy())
    assert (sigma.dropna() > 0).all()


def test_no_index_means_no_sigma(tables):
    sigma = T.event_sigma(tables["events"], tables["prices"], tables["market"], {})
    assert sigma.isna().all()


def test_targets_carry_the_standardised_car():
    events = pd.DataFrame({"event_id": ["a", "b"], "car_0_2": [0.03, -0.04]})
    feats = pd.DataFrame({"event_id": ["a", "b"], "vol_20d": [0.02, 0.02],
                          "sigma_est": [0.01, np.nan]})
    out = add_targets(events, feats).set_index("event_id")
    assert out.loc["a", "scar"] == pytest.approx(0.03 / (0.01 * np.sqrt(3)))
    assert out.loc["b", "scar_abs"] == pytest.approx(0.04 / (0.02 * np.sqrt(3)))


class Constant:
    def predict(self, X):
        return np.full(len(X), 0.8)


def test_v_is_lambda_times_scar_converted_back_with_sigma():
    profiles = pd.DataFrame({"person_id": ["p", "q"], "company_id": "C", "year": 2020,
                             "n_events": 0, "tone_q10": np.nan, "z_wiki": 4.0})
    deps = pd.DataFrame({"event_id": ["d1", "d2"], "z_wiki": [6.0, 6.0],
                         "tone_rel": np.nan, "scar": [-2.0, -1.2]})
    feats = pd.DataFrame({"event_id": ["d1", "d2"], "z_wiki": [6.0, 6.0]})
    scale = np.array([0.02, 0.04]) * np.sqrt(3)
    out = departure_value(Constant(), profiles, deps, feats, ["z_wiki"], actual_col="scar",
                          scale=scale)
    lam = 1.6 / 0.8
    assert out["lambda"].iloc[0] == pytest.approx(lam)
    assert np.allclose(out["v_std"], lam * 0.8)
    assert np.allclose(out["v_pct"], 100 * lam * 0.8 * scale)
