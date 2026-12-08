"""Nvidia 2026 case for the app: hand-sourced events above the share price (dossier §11.6).

Owner: ml session (app export). Writes the dict saved as app/data/case_study.json.

Inputs, all read-only:

- the hand-sourced events of `config/case_nvidia_events.csv` (quant, Q12), through
  ``kpr.validation.case_nvidia.load_case_events``; the timeline keeps the roles crisis,
  control and competing_news (the 2025-2026 window_event rows are keynotes and earnings of
  ordinary times);
- NVDA prices and the market indices of 2025-2026 written by data under
  `interim/case_nvidia/` (never the shared study tables: the case lies outside 2014-2025);
- optionally quant's `processed/validation/case_nvidia.json`, for the model verdict.

The abnormal return of each date is quant's own computation (``day_ars``: market model
against the equal-weight S&P 500 ^SPXEW, fitted on sessions -250 to -30 before the date), so
the app and the report show the same numbers. A single case is an illustration, not a
statistical test.
"""

from __future__ import annotations

import math
from collections.abc import Mapping

import pandas as pd

from kpr.build import events as E
from kpr.utils.logging import get_logger
from kpr.validation import case_nvidia as C

log = get_logger(__name__)

TIMELINE_ROLES = ("crisis", "control", "competing_news")
PERIOD = ("2026-11-01", "2026-12-31")
PERSON_NAME = "Jensen Huang"
NO_VERDICT = ("No model comparison yet: the end-2025 score is built on 2024-2025 data, the "
              "test split, which stays closed until the final test run (M12).")
EVENT_KEYS = ("event_id", "date_et", "time_et", "timing", "kind", "role", "speaker_is_huang",
              "event", "summary", "source_url", "date_confidence")


def _num(value) -> float | None:
    """JSON-safe float: NaN and None become None."""
    if value is None:
        return None
    value = float(value)
    return None if math.isnan(value) else value


def _reference(market: pd.DataFrame, markets: E.Markets, company: str,
               reference: str) -> tuple[str, pd.Series]:
    bench = market.loc[market["index_id"] == reference].set_index("date")["ret"].sort_index()
    if bench.empty:
        reference = markets.index_of(company)
        log.warning("case reference missing: %s used", reference)
        bench = markets.index_ret(reference)
    return reference, bench


def timeline_events(case_events: pd.DataFrame, stock: pd.Series, bench: pd.Series,
                    sessions: pd.DatetimeIndex, params: Mapping,
                    period: tuple[str, str] = PERIOD) -> list[dict]:
    """Rows of the timeline roles in `period`, each with the AR of its reaction session."""
    lo, hi = (pd.Timestamp(d) for d in period)
    rows = case_events[case_events["role"].isin(TIMELINE_ROLES)
                       & case_events["j0"].between(lo, hi)]
    out = []
    for r in rows.sort_values(["j0", "date_et", "event_id"]).to_dict("records"):
        item = {k: r[k] for k in EVENT_KEYS}
        item["date_et"] = r["date_et"].date().isoformat()
        item["j0"] = r["j0"].date().isoformat()
        item["speaker_is_huang"] = bool(r["speaker_is_huang"])
        item.update(session=None, ar=None, raw=None)
        try:
            day = C.day_ars(stock, bench, r["j0"], sessions, params, n=1)
            item.update(session=day["days"][0], ar=_num(day["ar"][0]), raw=_num(day["raw"][0]))
        except (ValueError, IndexError, KeyError) as exc:
            log.warning("%s: no abnormal return (%s)", r["event_id"], exc)
        out.append(item)
    by_day: dict[str, list[str]] = {}
    for item in out:
        if item["session"]:
            by_day.setdefault(item["session"], []).append(item["event_id"])
    for item in out:
        item["same_day_as"] = [e for e in by_day.get(item["session"], [])
                               if e != item["event_id"]]
    return out


def build_case_study(case_events: pd.DataFrame, prices: pd.DataFrame, market: pd.DataFrame,
                     *, quant_case: Mapping | None = None, company: str = C.COMPANY,
                     person: str = C.PERSON, reference: str = C.CASE_INDEX,
                     period: tuple[str, str] = PERIOD, universe=None,
                     params: Mapping | None = None) -> dict:
    """The app's case_study.json: price curve, timeline with ARs, absence window, verdict."""
    params = params or E.load_params()
    markets = E.Markets(prices, market, universe)
    sessions = markets.sessions(company)
    own = prices.loc[prices["company_id"] == company].sort_values("date")
    if own.empty:
        raise ValueError(f"no prices for {company}")
    stock = own.set_index("date")["ret"]
    reference, bench = _reference(market, markets, company, reference)
    lo, hi = (pd.Timestamp(d) for d in period)
    curve = own[own["date"].between(lo, hi)]
    absence = None
    try:
        span = C.span_car(stock, bench, *C.ABSENCE_WINDOW, sessions, params)
        absence = {"start": span["start"], "end": span["end"],
                   "n_sessions": int(span["n_sessions"]), "car": _num(span["car"]),
                   "raw": _num(span["raw"])}
    except (ValueError, IndexError, KeyError) as exc:
        log.warning("absence window: %s", exc)
    model = dict((quant_case or {}).get("model") or {})
    verdict = (quant_case or {}).get("verdict") or NO_VERDICT
    return {
        "version": 2,
        "title": "Nvidia, November-December 2026",
        "person_id": person, "person_name": PERSON_NAME, "company_id": company,
        "reference": reference,
        "estimation_window": list(params["returns"]["estimation_window"]),
        "period": [lo.date().isoformat(), hi.date().isoformat()],
        "prices": [{"date": d.date().isoformat(), "close_adj": _num(c), "ret": _num(r)}
                   for d, c, r in zip(curve["date"], curve["close_adj"], curve["ret"],
                                      strict=True)],
        "events": timeline_events(case_events, stock, bench, sessions, params, period),
        "absence": absence,
        "expected_abs_car": _num(model.get("expected_abs_car")),
        "verdict": verdict,
        "demo": False,
    }
