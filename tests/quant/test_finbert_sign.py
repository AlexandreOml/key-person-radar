"""Owner: quant session. FinBERT sign fallback when tone_rel is missing (task QR2)."""

import numpy as np
import pandas as pd
import pytest

from kpr.build import events as E

FIXTURES = E.REPO_ROOT / "tests" / "fixtures"
T = pd.Timestamp


@pytest.fixture(scope="module")
def tables():
    names = ("panel", "prices", "market", "earnings", "wiki_views", "gdelt_daily", "events",
             "headlines_tone")
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in names}


def test_tone_rel_first_then_finbert_then_neutral():
    params = E.load_params()
    thr = params["sign_fallback"]["finbert_net_threshold"]
    tone = pd.Series([-2.0, 0.5, np.nan, np.nan, np.nan, np.nan])
    net = pd.Series([0.9, -0.9, -(thr + 0.01), thr + 0.01, thr - 0.01, np.nan])
    sign, source = E.signs_with_fallback(tone, net, params)
    assert list(sign) == ["negative", "neutral", "negative", "positive", "neutral", "neutral"]
    assert list(source) == ["tone_rel", "tone_rel", "finbert", "finbert", "finbert", "none"]
    sign, source = E.signs_with_fallback(tone, None, params)
    assert list(sign[2:]) == ["neutral"] * 4 and set(source[2:]) == {"none"}


def test_only_the_shock_day_headlines_count():
    ev = pd.DataFrame({"person_id": ["p", "p", "q"],
                       "date_utc": [T("2020-03-02"), T("2020-03-03"), T("2020-03-02")]})
    tone = pd.DataFrame({"person_id": ["p", "q"], "date": [T("2020-03-02"), T("2020-03-03")],
                         "finbert_net": [-0.8, 0.8]})
    out = E.shock_day_finbert(ev, tone)
    # q's headline is the day after its shock: look-ahead, not used.
    assert out.iloc[0] == -0.8 and np.isnan(out.iloc[1]) and np.isnan(out.iloc[2])


def test_build_events_falls_back_on_finbert(tables):
    t = dict(tables)
    t["panel"] = t["panel"].assign(tone_rel=np.nan)  # no tone source, as on real data
    base = {n: t[n] for n in ("panel", "prices", "market", "earnings", "wiki_views",
                              "gdelt_daily")}
    without = E.build_events(**base, universe={})
    assert (without["sign"] == "neutral").all() and (without["sign_source"] == "none").all()
    ev = E.build_events(**base, universe={}, headlines_tone=t["headlines_tone"])
    fb = ev[ev["sign_source"] == "finbert"]
    assert len(fb) >= 5
    hits = fb.merge(t["headlines_tone"], left_on=["person_id", "date_utc"],
                    right_on=["person_id", "date"])
    assert len(hits) == len(fb)
    thr = E.load_params()["sign_fallback"]["finbert_net_threshold"]
    assert (E.sign_of(hits["finbert_net"], thr).to_numpy() == hits["sign"].to_numpy()).all()
    # The fixtures plant the same sign in tone and headlines.
    planted = fb.merge(t["events"][["event_id", "sign"]], on="event_id", suffixes=("", "_true"))
    assert len(planted) and (planted["sign"] == planted["sign_true"]).all()
    assert (ev.loc[ev["sign_source"] == "none", "sign"] == "neutral").all()
    E.finalize(ev, E.ne.load_candidates())  # schema unchanged


def test_tone_rel_wins_when_present(tables):
    base = {n: tables[n] for n in ("panel", "prices", "market", "earnings", "wiki_views",
                                   "gdelt_daily")}
    ev = E.build_events(**base, universe={}, headlines_tone=tables["headlines_tone"])
    assert (ev["sign_source"] == "tone_rel").all()
    ref = E.build_events(**base, universe={})
    assert ev["sign"].equals(ref["sign"])
