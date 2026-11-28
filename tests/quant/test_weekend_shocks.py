"""Owner: quant session. Shocks on a non-trading UTC day (weekend), dossier §6.5.

The panel (data session, D11) has one row per session: a Saturday shock sits on Monday's row
with Saturday's attention. build_events must give it back its real UTC day. The panel rows
are built with the panel's own functions, so the test follows the data session's rule.
"""

import numpy as np
import pandas as pd
import pytest

from kpr.build import events as E
from kpr.build import panel as P

START, END = "2020-01-01", "2021-06-30"
PERSON, COMPANY = "p_weekend", "WKND"
SATURDAY = pd.Timestamp("2021-04-24")
SUNDAY, MONDAY = SATURDAY + pd.Timedelta(days=1), SATURDAY + pd.Timedelta(days=2)


def _tables(sunday_views: float = 20_000.0):
    rng = np.random.default_rng(7)
    days = pd.date_range(START, END, freq="D")
    sessions = days[days.dayofweek < 5]
    views = pd.Series(1_000 * np.exp(rng.normal(0, 0.1, len(days))), index=days)
    views[SATURDAY], views[SUNDAY] = 60_000.0, sunday_views
    company = pd.Series(5_000 * np.exp(rng.normal(0, 0.1, len(days))), index=days)
    company[MONDAY] = 50_000.0  # the company page peaks on Monday, not on the shock day
    gdelt = pd.DataFrame({"person_id": PERSON, "date": days, "n_articles": 2,
                          "tone_mean": rng.normal(-1, 0.3, len(days)),
                          "tone_neg_share": 0.3, "tone_std": 1.0})
    gdelt.loc[gdelt.date == SATURDAY, ["n_articles", "tone_mean", "tone_neg_share"]] = [40, -6, 0.9]
    gdelt.loc[gdelt.date == SUNDAY, ["n_articles", "tone_mean", "tone_neg_share"]] = [25, -4, 0.8]
    gdelt.loc[gdelt.date == MONDAY, ["n_articles", "tone_mean", "tone_neg_share"]] = [15, -1, 0.5]

    daily = P.person_daily(views, gdelt, START, END)
    rows = P.collapse_to_sessions(daily, sessions)
    ret = pd.Series(rng.normal(0, 0.01, len(sessions)), index=sessions)
    panel = pd.DataFrame({
        "person_id": PERSON, "date": sessions, "company_id": COMPANY,
        "views": rows["views"].to_numpy(), "z_wiki": rows["z_wiki"].to_numpy(),
        "n_articles": rows["n_articles"].fillna(0).astype("int64").to_numpy(),
        "z_news": rows["z_news"].to_numpy(), "tone_rel": rows["tone_rel"].to_numpy(),
        "ret": ret.to_numpy(), "earnings_window": False, "vix": 20.0,
    })
    wiki = pd.concat([
        pd.DataFrame({"page_id": PERSON, "date": days, "views_total": views.to_numpy()}),
        pd.DataFrame({"page_id": E.company_page_id(COMPANY), "date": days,
                      "views_total": company.to_numpy()}),
    ], ignore_index=True)
    prices = pd.DataFrame({"company_id": COMPANY, "date": sessions, "ret": ret.to_numpy()})
    market = pd.DataFrame({"index_id": "^GSPC", "date": sessions,
                           "ret": rng.normal(0, 0.008, len(sessions))})
    earnings = pd.DataFrame({"company_id": pd.Series(dtype=str),
                             "date": pd.Series(dtype="datetime64[ns]")})
    return panel, prices, market, earnings, wiki, gdelt


def _events(**kw):
    panel, prices, market, earnings, wiki, gdelt = _tables(**kw)
    ev = E.build_events(panel, prices, market, earnings, wiki, gdelt, universe={})
    return ev[ev.date_utc.between(SATURDAY - pd.Timedelta(days=3), MONDAY)], panel, wiki


def test_the_panel_puts_the_saturday_shock_on_monday():
    panel = _tables()[0]
    monday = panel.set_index("date").loc[MONDAY]
    assert monday.n_articles == 40  # Saturday's articles, on Monday's row
    assert SATURDAY not in set(panel.date)


def test_saturday_shock_keeps_its_utc_day():
    ev, panel, wiki = _events()
    assert len(ev) == 1
    e = ev.iloc[0]
    assert e.date_utc == SATURDAY
    assert e.j0 == MONDAY  # first session on or after the UTC day
    assert e.event_id == f"{PERSON}-20210424"
    assert e.tone_neg_share == pytest.approx(0.9)  # Saturday's GDELT row, not Monday's 0.5
    assert e.n_articles == 40 and e.sign == "negative"
    # Company-page z read on the shock day: Saturday, not the company's own Monday peak.
    page = wiki[wiki.page_id == E.company_page_id(COMPANY)].set_index("date")["views_total"]
    assert e.z_company == pytest.approx(E.attention_z(page)[SATURDAY])
    assert e.z_company < 3 < E.attention_z(page)[MONDAY]
    assert "company_dominant" not in (e.exclusion_reason or "")


def test_sunday_wins_when_its_attention_is_larger():
    ev, _, _ = _events(sunday_views=200_000.0)
    assert list(ev.date_utc) == [SUNDAY]
    assert ev.iloc[0].tone_neg_share == pytest.approx(0.8)


def test_weekday_shocks_and_fixture_panels_are_unchanged():
    t = {n: pd.read_parquet(E.REPO_ROOT / "tests" / "fixtures" / f"{n}.parquet")
         for n in ("panel", "prices", "market", "earnings", "wiki_views", "gdelt_daily")}
    ev = E.build_events(t["panel"], t["prices"], t["market"], t["earnings"], t["wiki_views"],
                        t["gdelt_daily"], universe={})
    detected = E.detect_shocks(t["panel"])
    assert list(ev.date_utc) == list(pd.to_datetime(detected.date_utc))
    assert (ev.date_utc == ev.j0).all()
