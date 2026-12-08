"""Owner: data session. Nvidia 2026 case files (quant Q12, dossier §11.6), offline tests."""

import numpy as np
import pandas as pd

from kpr.collect import case_nvidia as C
from kpr.schemas import validate


def _hist(start, n, price=100.0):
    idx = pd.bdate_range(start, periods=n, name="date")
    close = price * np.exp(np.cumsum(np.full(n, 0.01)))
    return pd.DataFrame({"Close": close, "Adj Close": close, "Volume": 1e6,
                         "Stock Splits": 0.0}, index=idx)


def test_last_complete_day_is_yesterday():
    assert C.last_complete_day(pd.Timestamp("2026-12-08")) == "2026-12-07"


def test_market_file_has_every_index_and_drops_bars_after_the_end(monkeypatch):
    # yfinance may return today's intraday bar: it must not reach the file
    monkeypatch.setattr(C, "fetch_history", lambda t, s, e, refresh=False: _hist("2026-11-30", 7))
    m = C.case_market("2026-11-30", "2026-12-07")
    validate(m, "market")
    assert set(m["index_id"]) == set(C.INDICES) and {"^SPXEW", "XMAG"} <= set(C.INDICES)
    assert m["date"].max() == pd.Timestamp("2026-12-07")


def test_prices_file_follows_the_prices_contract(monkeypatch):
    monkeypatch.setattr(C, "fetch_history", lambda t, s, e, refresh=False: _hist("2026-11-30", 6))
    monkeypatch.setattr(C, "fetch_shares", lambda t, s, e, refresh=False: pd.Series(
        [1e9], index=pd.DatetimeIndex(["2026-11-30"], name="date"), name="shares"))
    p = C.case_prices("2026-11-30", "2026-12-07")
    validate(p, "prices")
    assert sorted(p["company_id"].unique()) == sorted(C.COMPANIES)
    assert np.allclose(p.groupby("company_id")["ret"].apply(lambda s: s.iloc[1:]).values, 0.01)
