"""Nvidia 2026 out-of-period case study.

Owner: quant session. Task Q12 in PARALLEL_SESSIONS.md §7. Dossier §11.6.

A single case proves nothing statistically: it is an illustration (the hook of the defence
and of the app). Steps of §11.6:

1. Source the event: the attention peak is read in Jensen Huang's 2026 Wikipedia views
   (``find_attention_peaks``); a date sourced by hand overrides it (``--date``).
2. Real CAR of Nvidia on [0, 2] and [0, 5], net of the market, next to the raw return; the
   same windows for sector peers (if the whole sector fell, Huang's own effect is smaller).
3. Competing news the same days: earnings releases within the window and the person's
   headlines (``competing_news``), and the hand-sourced rows of
   `config/case_nvidia_events.csv` (``load_case_events``) whose J0 falls in [0, 5] or in
   the estimation window (``case_events_near``).
4. Model comparison: Huang's S-, S+ and V at the end of 2025 and the reaction they imply
   for a shock of this sign (``model_expectation``).
5. Honest verdict: consistent, underestimated or overestimated (``verdict``).

Beyond the five steps, for the November 2026 crisis
(decisions/quant/2026-12-08-case-nvidia-2026.md):

- three hand-sourced dates (``CRISIS_RUNS``, rows with role = crisis): the resignation, the
  reinstatement, and the memo and probe, whose date is approximate (``--crisis-runs``);
- the "absence" window, CAR from 2026-11-09 to 2026-11-20 (``span_car``);
- a control: the earnings of 2026-11-17 hosted without Huang, AR that day and the next
  (``day_ars``);
- every CAR against several references (``benchmark_returns``): the universe index
  (S&P 500), QQQ, an index without NVDA, and an equal-weight portfolio of the peers.

The case lies outside the 2014-2025 study period, so its data (prices and pageviews of
2026) are read from separate files given on the command line, never from the shared
study tables, so that no 2026 row can reach the events or the models.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from kpr.build import events as E
from kpr.build import returns as R
from kpr.utils.logging import get_logger

log = get_logger(__name__)

PERSON, COMPANY, YEAR = "jensen_huang", "NVDA", 2026
PEERS = ("AMD", "INTC", "ASML")  # semiconductors of the universe
WINDOWS = {"car_0_2": (0, 2), "car_0_5": (0, 5)}
# Ratio actual / expected magnitude inside this band reads as "consistent".
CONSISTENT_BAND = (0.5, 2.0)

# Hand-sourced events of 2025-2026, written by the user (config file owned by quant).
CASE_EVENTS_PATH = E.REPO_ROOT / "config" / "case_nvidia_events.csv"
CASE_COLUMNS = ("event_id", "date_et", "time_et", "j0", "timing", "kind", "role",
                "speaker_is_huang", "event", "summary", "source_url", "date_confidence")
ROLES = ("crisis", "competing_news", "control", "window_event")
TIMINGS = ("pre_open", "intraday", "after_close", "non_trading_day")
CONFIDENCE = ("verified", "approx")
# The November 2026 crisis: (date_et of a role = crisis row, sign of the shock).
CRISIS_RUNS = (("2026-11-12", "negative"),   # resignation (HC029)
               ("2026-11-23", "positive"),   # reinstatement (HC031)
               ("2026-11-08", "negative"))   # memo and probe (HC027), approximate date
ABSENCE_WINDOW = ("2026-11-09", "2026-11-20")
CONTROL_DAY = "2026-11-17"  # earnings hosted without Huang (HC030)
NEWS_WINDOW = (0, 5)
# Main reference of the case: the equal-weight S&P 500, where NVDA weighs about 0.2 %
# (about 10 % in ^GSPC and QQQ, which then move with NVDA). Falls back to the universe index
# when the market file does not have it.
CASE_INDEX = "^SPXEW"
# References compared with it; missing ones are skipped. "peers" is built from prices.
BENCHMARKS = ("^SPXEW", "^GSPC", "QQQ", "XMAG")
PEERS_BENCHMARK = "peers"


def find_attention_peaks(views: pd.DataFrame, page_id: str, year: int, top: int = 3,
                         params: Mapping | None = None) -> pd.DataFrame:
    """The `top` days of `year` with the highest attention z-score of the page (§7.1)."""
    att = (params or E.load_params())["attention"]
    s = views[views["page_id"] == page_id].set_index("date")["views_total"].sort_index()
    if s.empty:
        raise ValueError(f"no views for page {page_id!r}")
    z = E.attention_z(s, att["window_days"], att["gap_days"]).rename("z_wiki")
    out = pd.concat([s.rename("views"), z], axis=1)
    out = out[out.index.year == year].dropna(subset=["z_wiki"])
    return out.sort_values("z_wiki", ascending=False).head(top)


def case_cars(prices: pd.DataFrame, market: pd.DataFrame, companies: Sequence[str],
              day: pd.Timestamp, universe=None, params: Mapping | None = None,
              index_id: str | None = None) -> pd.DataFrame:
    """CAR on [0, 2] and [0, 5] (market model) plus raw and market returns, per company.

    `index_id` is the reference of every company when the market file has it; otherwise
    each company keeps its universe index.
    """
    params = params or E.load_params()
    markets = E.Markets(prices, market, universe)
    if index_id is not None and markets.index_ret(index_id).empty:
        log.warning("index %s not in the market file: universe indices used", index_id)
        index_id = None
    stock = {c: g.set_index("date")["ret"].sort_index() for c, g in prices.groupby("company_id")}
    rows = []
    for cid in companies:
        if cid not in stock:
            log.warning("no prices for %s", cid)
            continue
        j0 = markets.j0(cid, day)
        if pd.isna(j0):
            continue
        res = R.event_abnormal_returns(
            stock[cid], markets.index_ret(index_id or markets.index_of(cid)), j0,
            sessions=markets.sessions(cid),
            estimation_window=tuple(params["returns"]["estimation_window"]),
            event_window=(-10, 10))
        f = res.frame
        row = {"company_id": cid, "j0": j0, "index_id": index_id or markets.index_of(cid),
               "beta": res.fit.params.get("beta", np.nan),
               "n_est": res.fit.n_obs}
        for name, (lo, hi) in WINDOWS.items():
            days = f.loc[lo:hi]
            row[name] = res.car(lo, hi)
            row[f"raw_{name[4:]}"] = days["ret"].sum() if days["ret"].notna().all() else np.nan
            row[f"market_{name[4:]}"] = days["ret_m"].sum()
        rows.append(row)
    return pd.DataFrame(rows).set_index("company_id")


def competing_news(day: pd.Timestamp, company: str, person: str, earnings: pd.DataFrame,
                   headlines: pd.DataFrame | None = None, days: int = 5) -> dict:
    """Earnings releases within `days` days and the person's headlines of the day."""
    near = earnings[(earnings["company_id"] == company)
                    & ((earnings["date"] - day).dt.days.abs() <= days)]
    out = {"earnings_dates": [d.date().isoformat() for d in near["date"]], "headlines": []}
    if headlines is not None and len(headlines):
        h = headlines[(headlines["person_id"] == person)
                      & ((headlines["date"] - day).dt.days.abs() <= 1)]
        out["headlines"] = h["title"].head(20).tolist()
    return out


def load_case_events(path: str | Path = CASE_EVENTS_PATH) -> pd.DataFrame:
    """Read and check the hand-sourced events (dates and J0 as Timestamps, flags as bool).

    `j0` is the reaction session given in the file (same day before 16:00 New York time on a
    trading day, else the next session); `date_confidence` is verified or approx.
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if tuple(df.columns) != CASE_COLUMNS:
        raise ValueError(f"{path}: columns must be {CASE_COLUMNS}, got {tuple(df.columns)}")
    for col, allowed in (("role", ROLES), ("timing", TIMINGS),
                         ("date_confidence", CONFIDENCE)):
        bad = sorted(set(df[col]) - set(allowed))
        if bad:
            raise ValueError(f"{path}: unknown {col} {bad}; allowed: {allowed}")
    flags = df["speaker_is_huang"].str.lower()
    if not flags.isin(["true", "false"]).all():
        raise ValueError(f"{path}: speaker_is_huang must be true or false")
    df["speaker_is_huang"] = flags.eq("true")
    df["date_et"] = pd.to_datetime(df["date_et"], format="%Y-%m-%d")
    df["j0"] = pd.to_datetime(df["j0"], format="%Y-%m-%d")
    if df["event_id"].duplicated().any():
        raise ValueError(f"{path}: duplicate event_id")
    lag = (df["j0"] - df["date_et"]).dt.days
    if ((lag < 0) | (lag > 4)).any():
        raise ValueError(f"{path}: j0 must be 0 to 4 days after date_et")
    return df


def crisis_row(case_events: pd.DataFrame, date: str | pd.Timestamp) -> pd.Series | None:
    """The role = crisis row dated `date` (New York day), or None."""
    rows = case_events[(case_events["role"] == "crisis")
                       & (case_events["date_et"] == pd.Timestamp(date))]
    if len(rows) > 1:
        raise ValueError(f"several crisis rows on {date}: {rows['event_id'].tolist()}")
    return rows.iloc[0] if len(rows) else None


def case_events_near(case_events: pd.DataFrame, j0: pd.Timestamp, sessions: pd.DatetimeIndex,
                     window: tuple[int, int] = NEWS_WINDOW,
                     estimation_window: tuple[int, int] = (-250, -30),
                     exclude: str | None = None) -> dict:
    """Rows whose J0 falls in the event `window` or in the estimation window of a shock.

    Positions are counted in `sessions` (a J0 that is not a session moves to the next one).
    In the window, any row competes with the shock (the row of the shock itself, `exclude`,
    is left out). In the estimation window, a row means the normal-return fit includes a
    day with news of its own (a keynote, earnings): flagged, not removed.
    """
    sessions = pd.DatetimeIndex(sessions)
    p0 = sessions.searchsorted(pd.Timestamp(j0))
    out: dict = {"in_window": [], "in_estimation_window": []}
    for row in case_events.itertuples(index=False):
        if row.event_id == exclude:
            continue
        pos = sessions.searchsorted(row.j0)
        if pos >= len(sessions):
            continue
        k = int(pos - p0)
        item = {"event_id": row.event_id, "j0": row.j0.date().isoformat(), "k": k,
                "role": row.role, "speaker_is_huang": bool(row.speaker_is_huang),
                "event": row.event, "date_confidence": row.date_confidence}
        if window[0] <= k <= window[1]:
            out["in_window"].append(item)
        elif estimation_window[0] <= k <= estimation_window[1]:
            out["in_estimation_window"].append(item)
    return out


def benchmark_returns(prices: pd.DataFrame, market: pd.DataFrame,
                      benchmarks: Sequence[str] = BENCHMARKS,
                      peers: Sequence[str] = PEERS) -> dict[str, pd.Series]:
    """Daily returns of each reference: the market indices found, plus the peer portfolio.

    The peer portfolio is the equal-weight mean of the peers' daily log returns, on days
    where every peer has one (a close approximation of the log return of an equal-weight
    portfolio at daily horizon). It excludes the company, unlike the indices, where NVDA
    weighs about 10 % and pulls the reference with it.
    """
    out = {}
    for b in benchmarks:
        r = market.loc[market["index_id"] == b].set_index("date")["ret"].sort_index()
        if r.empty:
            log.warning("reference %s not in the market file: skipped", b)
            continue
        out[b] = r
    wide = (prices[prices["company_id"].isin(peers)]
            .pivot_table(index="date", columns="company_id", values="ret"))
    if len(peers) and set(peers) <= set(wide.columns):
        out[PEERS_BENCHMARK] = wide[list(peers)].dropna().mean(axis=1).sort_index()
    else:
        log.warning("peer portfolio skipped: prices missing for %s",
                    sorted(set(peers) - set(wide.columns)))
    return out


def _fit(stock: pd.Series, bench: pd.Series, j0: pd.Timestamp, sessions: pd.DatetimeIndex,
         params: Mapping, event_window: tuple[int, int]) -> R.EventAR:
    return R.event_abnormal_returns(
        stock, bench, j0, sessions=sessions, event_window=event_window,
        estimation_window=tuple(params["returns"]["estimation_window"]))


def benchmark_cars(stock: pd.Series, refs: Mapping[str, pd.Series], j0: pd.Timestamp,
                   sessions: pd.DatetimeIndex, params: Mapping) -> dict:
    """CAR[0, 2] and CAR[0, 5] of one stock against each reference, with beta."""
    out = {}
    for name, bench in refs.items():
        try:
            res = _fit(stock, bench, j0, sessions, params, (0, 5))
        except ValueError as exc:
            log.warning("reference %s: %s", name, exc)
            continue
        row = {"beta": res.fit.params.get("beta", np.nan), "n_est": res.fit.n_obs}
        for wname, (lo, hi) in WINDOWS.items():
            row[wname] = res.car(lo, hi)
            row[f"ref_{wname[4:]}"] = float(res.frame.loc[lo:hi, "ret_m"].sum())
        out[name] = row
    return out


def span_car(stock: pd.Series, bench: pd.Series, start, end, sessions: pd.DatetimeIndex,
             params: Mapping) -> dict:
    """CAR over the sessions from `start` to `end` (both included), fitted before `start`."""
    sessions = pd.DatetimeIndex(sessions)
    inside = sessions[(sessions >= pd.Timestamp(start)) & (sessions <= pd.Timestamp(end))]
    if inside.empty:
        raise ValueError(f"no session between {start} and {end}")
    res = _fit(stock, bench, inside[0], sessions, params, (0, len(inside) - 1))
    f = res.frame
    return {"start": inside[0].date().isoformat(), "end": inside[-1].date().isoformat(),
            "n_sessions": len(inside), "car": res.car(0, len(inside) - 1),
            "raw": float(f["ret"].sum()) if f["ret"].notna().all() else np.nan,
            "ref": float(f["ret_m"].sum()), "beta": res.fit.params.get("beta", np.nan)}


def day_ars(stock: pd.Series, bench: pd.Series, day, sessions: pd.DatetimeIndex,
            params: Mapping, n: int = 2) -> dict:
    """AR of the session of `day` and of the `n` - 1 next sessions, and their sum."""
    sessions = pd.DatetimeIndex(sessions)
    j0 = sessions[sessions.searchsorted(pd.Timestamp(day))]
    res = _fit(stock, bench, j0, sessions, params, (0, n - 1))
    f = res.frame
    return {"days": [d.date().isoformat() for d in f["date"]],
            "ar": [float(v) for v in f["ar"]], "raw": [float(v) for v in f["ret"]],
            "car": res.car(0, n - 1)}


def crisis_windows(prices: pd.DataFrame, market: pd.DataFrame, *, company: str = COMPANY,
                   peers: Sequence[str] = PEERS, benchmarks: Sequence[str] = BENCHMARKS,
                   absence: tuple[str, str] = ABSENCE_WINDOW, control_day: str = CONTROL_DAY,
                   universe=None, params: Mapping | None = None) -> dict:
    """The absence window and the control day of the company, against every reference."""
    params = params or E.load_params()
    markets = E.Markets(prices, market, universe)
    sessions = markets.sessions(company)
    stock = prices.loc[prices["company_id"] == company].set_index("date")["ret"].sort_index()
    refs = benchmark_returns(prices, market, benchmarks, peers)
    out: dict = {"absence": {}, "control": {}, "absence_window": list(absence),
                 "control_day": control_day}
    for name, bench in refs.items():
        try:
            out["absence"][name] = span_car(stock, bench, *absence, sessions, params)
            out["control"][name] = day_ars(stock, bench, control_day, sessions, params)
        except ValueError as exc:
            log.warning("reference %s: %s", name, exc)
    return json.loads(json.dumps(out, default=float))


MODEL_KEYS = ("s_minus", "s_plus", "s_minus_lo", "s_minus_hi", "s_plus_lo", "s_plus_hi",
              "v_pct", "v_lo", "v_hi", "s_minus_raw", "s_plus_raw", "n_events")


def model_expectation(scores: pd.DataFrame, person: str, company: str, year: int,
                      sign: str = "negative") -> dict:
    """End-of-`year` scores and the CAR magnitude they imply for a shock of `sign`.

    s_minus_raw / s_plus_raw are sensitivities "in % of CAR" (§10.6): the expected
    magnitude of the reaction to a typical negative / positive shock. They are missing while
    no event of the person-year has a sign (contract #60): expected_abs_car is then None.
    """
    row = scores[(scores["person_id"] == person) & (scores["company_id"] == company)
                 & (scores["year"] == year)]
    if row.empty:
        raise ValueError(f"no score for {person} at {company} in {year}")
    r = row.iloc[0]
    raw = r["s_minus_raw"] if sign == "negative" else r["s_plus_raw"]
    out = {k: (float(r[k]) if pd.notna(r[k]) else None) for k in MODEL_KEYS}
    expected = float(raw) / 100.0 if pd.notna(raw) else None
    out.update(year=year, sign=sign, expected_abs_car=expected)
    return out


def verdict(actual_car: float, expected_abs_car: float | None,
            band: tuple[float, float] = CONSISTENT_BAND) -> str:
    """consistent / underestimated / overestimated from |actual| / expected."""
    if expected_abs_car is None or not np.isfinite(expected_abs_car):
        return "not computable: S- / S+ not estimable yet (no signed event)"
    if not np.isfinite(actual_car) or not expected_abs_car:
        return "not computable"
    ratio = abs(actual_car) / expected_abs_car
    if ratio < band[0]:
        return f"overestimated (actual is {ratio:.1f}x the expected magnitude)"
    if ratio > band[1]:
        return f"underestimated (actual is {ratio:.1f}x the expected magnitude)"
    return f"consistent (actual is {ratio:.1f}x the expected magnitude)"


def _markdown_table(df: pd.DataFrame) -> str:
    """Small Markdown table (no extra dependency); floats with 4 decimals."""
    def cell(v):
        if isinstance(v, float):
            if np.isnan(v):
                return ""
            return f"{int(v)}" if v.is_integer() and abs(v) >= 1 else f"{v:.4f}"
        return str(v)

    header = ["", *map(str, df.columns)]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for idx, row in df.iterrows():
        lines.append("| " + " | ".join([str(idx), *map(cell, row.tolist())]) + " |")
    return "\n".join(lines)


def _score(value, fmt: str = "{}") -> str:
    return "not estimable yet" if value is None else fmt.format(value)


def _benchmark_lines(case: Mapping) -> list[str]:
    refs = case.get("benchmarks")
    if not refs:
        return []
    return [f"## {case['company']} against other references", "",
            _markdown_table(pd.DataFrame(refs).T), ""]


def _case_event_lines(case: Mapping) -> list[str]:
    near = case["news"].get("case_events")
    if near is None:
        return []

    def fmt(r):
        who = "Huang" if r["speaker_is_huang"] else "not Huang"
        return f"  - k = {r['k']:+d}, {r['j0']} {r['event_id']} ({r['role']}, {who}): {r['event']}"

    lines = [f"- Hand-sourced events with J0 in [0, 5]: {len(near['in_window']) or 'none'}"]
    lines += [fmt(r) for r in near["in_window"]]
    lines.append("- Hand-sourced events in the estimation window (inside the normal-return "
                 f"fit): {len(near['in_estimation_window']) or 'none'}")
    lines += [fmt(r) for r in near["in_estimation_window"]]
    return lines


def windows_report(windows: Mapping, company: str = COMPANY) -> str:
    """Markdown tables of the absence window and of the control day."""
    a0, a1 = windows["absence_window"]
    control = {k: {"day_0": v["ar"][0], "day_1": v["ar"][1] if len(v["ar"]) > 1 else np.nan,
                   "car": v["car"]} for k, v in windows["control"].items()}
    return "\n".join([
        f"## Absence window: {company} CAR from {a0} to {a1}", "",
        _markdown_table(pd.DataFrame(windows["absence"]).T), "",
        f"## Control: earnings of {windows['control_day']} hosted without Huang "
        "(AR that day and the next)", "",
        _markdown_table(pd.DataFrame(control).T), ""])


def report(case: Mapping) -> str:
    """Markdown summary of the case for the report and the app."""
    cars = pd.DataFrame(case["cars"]).T
    m = case["model"]
    lines = [
        f"# Case study: {case['company']} / {case['person']} ({case['date']})",
        "",
        f"Date source: {case['date_source']}. J0 = {case['j0']}.",
        *([f"**Approximate date** ({case['case_event_id']}): the exact hour is not known; "
           "read this run as indicative."] if case.get("approximate_date") else []),
        "",
        "## Returns (net of the market)",
        "",
        _markdown_table(cars),
        "",
        *_benchmark_lines(case),
        "## Competing news",
        "",
        f"- Earnings within 5 days: {case['news']['earnings_dates'] or 'none'}",
        f"- Headlines of the day: {len(case['news']['headlines'])}",
        *_case_event_lines(case),
        "- To check by hand: export restrictions, customer announcements, sector moves.",
        "",
        "## Model",
        "",
        f"- Scores at the end of {m['year']}: S- {_score(m['s_minus'])}, "
        f"S+ {_score(m['s_plus'])}, V {_score(m['v_pct'], '{} %')}",
        f"- Expected |CAR| for a {m['sign']} shock: "
        f"{_score(m['expected_abs_car'], '{:.2%}')}",
        f"- Verdict: **{case['verdict']}**",
        "",
        "A single case is an illustration, not a statistical test (dossier §11.6).",
    ]
    return "\n".join(lines)


def run_case(views: pd.DataFrame, prices: pd.DataFrame, market: pd.DataFrame,
             scores: pd.DataFrame, earnings: pd.DataFrame, *, person: str = PERSON,
             company: str = COMPANY, peers: Sequence[str] = PEERS, year: int = YEAR,
             date: str | None = None, sign: str = "negative",
             headlines: pd.DataFrame | None = None, universe=None,
             case_events: pd.DataFrame | None = None,
             benchmarks: Sequence[str] = BENCHMARKS, index_id: str | None = CASE_INDEX,
             allow_test_scores: bool = False) -> dict:
    """All steps of §11.6; returns a JSON-ready dict.

    With `case_events`, a `date` that matches a role = crisis row takes the row's J0 (which
    knows the hour: after the close means the next session) and its date confidence, and the
    hand-sourced rows near the shock are listed. CARs against every reference of
    `benchmarks` (plus the peer portfolio) are added under "benchmarks".

    The ex ante score of `year` - 1 is read only if that year is before the test split, or
    if `allow_test_scores` is set, which is for after the user's go for the final test run
    (M12): an end-2025 score is built on 2024-2025 data, the test split (§9.5).
    """
    params = E.load_params()
    row = None
    if date:
        day, source = pd.Timestamp(date), "sourced by hand (--date)"
        if case_events is not None and (row := crisis_row(case_events, day)) is not None:
            day = row["j0"]
            source = (f"sourced by hand (--date, {row['event_id']}, "
                      f"{'approximate date' if row['date_confidence'] == 'approx' else 'verified'}"
                      f"): {row['event']}")
    else:
        peaks = find_attention_peaks(views, person, year)
        day = peaks.index[0]
        source = f"highest attention z-score of {year} (z = {peaks['z_wiki'].iloc[0]:.1f})"
    cars = case_cars(prices, market, [company, *peers], day, universe, params, index_id)
    if company not in cars.index:
        raise ValueError(f"no CAR for {company} around {day.date()}")
    j0 = cars.loc[company, "j0"]
    empty = dict.fromkeys(MODEL_KEYS) | {"year": year - 1, "sign": sign,
                                         "expected_abs_car": None}
    test_start = pd.Timestamp(params["splits"]["test"][0]).year
    if year - 1 >= test_start and not allow_test_scores:
        model = empty
        why = (f"not computed before the go for the final test run (M12): the end-{year - 1} "
               f"score is built on test-period data ({test_start} onwards)")
    else:
        try:
            model, why = model_expectation(scores, person, company, year - 1, sign), None
        except ValueError:
            model = empty
            why = f"not computable: no score for {person} at {company} at the end of {year - 1}"
    news = competing_news(day, company, person, earnings, headlines)
    markets = E.Markets(prices, market, universe)
    sessions = markets.sessions(company)
    if case_events is not None:
        news["case_events"] = case_events_near(
            case_events, j0, sessions, estimation_window=tuple(
                params["returns"]["estimation_window"]),
            exclude=None if row is None else row["event_id"])
    stock = prices.loc[prices["company_id"] == company].set_index("date")["ret"].sort_index()
    refs = benchmark_returns(prices, market, benchmarks, peers)
    return json.loads(json.dumps({
        "person": person, "company": company, "date": pd.Timestamp(date or day).date().isoformat(),
        "date_source": source, "j0": j0.date().isoformat(), "sign": sign,
        "case_event_id": None if row is None else row["event_id"],
        "date_confidence": None if row is None else row["date_confidence"],
        "approximate_date": bool(row is not None and row["date_confidence"] == "approx"),
        "cars": json.loads(cars.drop(columns="j0").to_json(orient="index")),
        "benchmarks": benchmark_cars(stock, refs, j0, sessions, params),
        "news": news,
        "model": model,
        "verdict": why or verdict(cars.loc[company, "car_0_2"], model["expected_abs_car"]),
    }, default=float))


def run_crisis(views: pd.DataFrame, prices: pd.DataFrame, market: pd.DataFrame,
               scores: pd.DataFrame, earnings: pd.DataFrame, case_events: pd.DataFrame, *,
               runs: Sequence[tuple[str, str]] = CRISIS_RUNS,
               absence: tuple[str, str] = ABSENCE_WINDOW, control_day: str = CONTROL_DAY,
               **kwargs) -> dict:
    """The crisis runs, the absence window and the control day in one JSON-ready dict.

    The top level is the first run (the main case, the shape read by the app export); the
    other runs are under "runs", the windows under "windows".
    """
    out = [run_case(views, prices, market, scores, earnings, date=d, sign=s,
                    case_events=case_events, **kwargs) for d, s in runs]
    keep = {k: kwargs[k] for k in ("company", "peers", "benchmarks", "universe") if k in kwargs}
    windows = crisis_windows(prices, market, absence=absence, control_day=control_day, **keep)
    return out[0] | {"runs": out, "windows": windows}


def crisis_report(case: Mapping) -> str:
    """Markdown report of every run, then the absence window and the control day."""
    parts = [report(r) for r in case["runs"]]
    parts.append(windows_report(case["windows"], case["company"]))
    return "\n\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    from kpr.utils.io import data_dir, read_table, use_fixtures

    parser = argparse.ArgumentParser(prog="python -m kpr.validation.case_nvidia",
                                     description="Nvidia 2026 case study (dossier §11.6).")
    parser.add_argument("--views", type=Path, help="2026 pageviews parquet (wiki_views columns)")
    parser.add_argument("--prices", type=Path, help="2025-2026 prices parquet (prices columns)")
    parser.add_argument("--market", type=Path, help="2025-2026 index parquet (market columns)")
    parser.add_argument("--date", help="event day sourced by hand (YYYY-MM-DD)")
    parser.add_argument("--person", default=PERSON)
    parser.add_argument("--company", default=COMPANY)
    parser.add_argument("--peers", nargs="*", default=list(PEERS))
    parser.add_argument("--year", type=int, default=YEAR)
    parser.add_argument("--sign", choices=["negative", "positive"], default="negative")
    parser.add_argument("--case-events", type=Path, default=CASE_EVENTS_PATH,
                        help="hand-sourced events CSV (default: config/case_nvidia_events.csv)")
    parser.add_argument("--benchmarks", nargs="*", default=list(BENCHMARKS),
                        help="index_id references of the market file (plus the peers)")
    parser.add_argument("--index", default=CASE_INDEX,
                        help="main reference of the case (default ^SPXEW, else universe index)")
    parser.add_argument("--after-m12-go", action="store_true",
                        help="read the end-of-previous-year score even if it is in the test "
                             "split; only after the user's written go for M12")
    parser.add_argument("--crisis-runs", action="store_true",
                        help="the three November 2026 dates, the absence window and the "
                             "control day, written to case_nvidia.json")
    parser.add_argument("--out-dir", type=Path, help="default: processed/validation/")
    args = parser.parse_args(argv)

    def table(path, name):
        return pd.read_parquet(path) if path else read_table(name)

    tables = (table(args.views, "wiki_views"), table(args.prices, "prices"),
              table(args.market, "market"), read_table("scores"), read_table("earnings"))
    common = {"person": args.person, "company": args.company, "peers": args.peers,
              "year": args.year, "benchmarks": args.benchmarks, "index_id": args.index,
              "allow_test_scores": args.after_m12_go}
    events = load_case_events(args.case_events)
    if args.crisis_runs:
        case = run_crisis(*tables, events, **common)
        text, stem = crisis_report(case), "case_nvidia"
    else:
        case = run_case(*tables, date=args.date, sign=args.sign, case_events=events, **common)
        text = report(case)
        # A single hand-sourced date gets its own file; case_nvidia.json is the main case.
        stem = f"case_nvidia_{case['date']}" if args.date else "case_nvidia"
    print(text)

    out_dir = args.out_dir
    if out_dir is None and not use_fixtures():
        out_dir = data_dir() / "processed" / "validation"
    if out_dir is None:
        log.info("fixtures: nothing written (pass --out-dir)")
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{stem}.json").write_text(json.dumps(case, indent=2), encoding="utf-8")
    (out_dir / f"{stem}.md").write_text(text + "\n", encoding="utf-8")
    log.info("wrote %s", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
