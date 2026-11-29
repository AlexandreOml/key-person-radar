"""Normal volatility of each event, for standardised abnormal returns (task MR3).

Owner: ml session. Dossier §7.5 (market model), §9.1 (the absolute target serves V).

sigma = standard deviation of the market-model residuals on the estimation window [J-250, J-30]
of each event, computed with the quant session's own functions (`kpr.build.returns`, read only,
same estimation window and trading sessions as the events table). The standardised abnormal
return is SCAR = CAR[0, 2] / (sigma * sqrt(3)): the reaction in units of the stock's normal
3-session move, so that a volatile stock does not look sensitive just because it is volatile.

The market index of a company comes from the universe (`market_index`); a company without one
gets no sigma (the caller falls back to vol_20d), never an index guessed from returns that
include the future.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from kpr.utils.logging import get_logger

log = get_logger(__name__)

SESSIONS_PER_WINDOW = 3  # CAR[0, 2]


def event_sigma(events: pd.DataFrame, prices: pd.DataFrame, market: pd.DataFrame,
                index_of: dict[str, str]) -> pd.Series:
    """Daily residual sigma of the market model on [J-250, J-30], one value per event_id."""
    from kpr.build import returns as R
    from kpr.build.events import Markets
    from kpr.build.events import load_params as quant_params

    est = tuple(quant_params()["returns"]["estimation_window"])
    ev = events.loc[events["j0"].notna(), ["event_id", "company_id", "j0"]]
    out = pd.Series(np.nan, index=pd.Index(events["event_id"], name="event_id"), name="sigma")
    if ev.empty:
        return out
    markets = Markets(prices, market)  # exchange sessions as in the events table
    mapping = {c: index_of[c] for c in ev["company_id"].unique() if index_of.get(c)}
    known = ev[ev["company_id"].isin(mapping)]
    if known.empty:
        return out
    cars = R.compute_cars(known, prices, market, mapping, windows={"car_0_2": (0, 2)},
                          estimation_window=est, sessions_for=markets.sessions)
    out.loc[cars["event_id"].to_numpy()] = cars["sigma"].to_numpy(float)
    return out


def standardise(car: pd.Series, sigma: pd.Series, fallback: pd.Series) -> tuple[pd.Series, int]:
    """SCAR = CAR / (sigma * sqrt(3)); sigma falls back to `fallback` (vol_20d) when missing.

    Returns the SCAR and the number of events that used the fallback.
    """
    used = sigma.where(sigma > 0)
    n_fallback = int((used.isna() & fallback.notna()).sum())
    used = used.fillna(fallback.where(fallback > 0))
    return car / (used * np.sqrt(SESSIONS_PER_WINDOW)), n_fallback
