"""Feature matrix (5 families), no look-ahead.

Owner: ml session. Task M2 in PARALLEL_SESSIONS.md §7. Dossier §9.2.

One row per event of the `events` table. Every feature is known at the latest on J0:
attention and tone come from the shock day (date_utc <= j0), price-based context from the
sessions strictly before J0 (except the market return and VIX of J0, listed in §9.2), and
yearly attention ratios from the previous calendar year.

Families (§9.2):
  A intensity    z_wiki, z_news, log_views, log_articles, peak_days, local_en_ratio
  B tone         tone_rel, tone_neg_share, tone_std, finbert_net, tone_neg, tone_pos
  C person       role_*, founder, ceo_age, tenure_years, attention_share, views_ratio
  D specificity  z_company, specificity
  E market       log_mcap, vol_20d, car_m5_m1, vix, mkt_ret_j0, region_*, sector_*
  interactions   tone_x_attention, tone_x_founder

Scaling is NOT done here: it belongs inside each model's scikit-learn pipeline, fitted on
the training fold only (§9.2, LAB 4 Q5). Categorical variables are one-hot encoded on fixed
category lists, which uses no data and therefore cannot leak.

Run: python -m kpr.build.features   (KPR_USE_FIXTURES=1 to read the fixtures)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from kpr.utils.io import read_table, use_fixtures, write_table
from kpr.utils.logging import get_logger

log = get_logger(__name__)

CONFIG_DIR = Path(__file__).resolve().parents[3] / "config"
DAY = np.timedelta64(1, "D")

FAMILIES = {
    "A_intensity": ["z_wiki", "z_news", "log_views", "log_articles", "peak_days",
                    "local_en_ratio"],
    "B_tone": ["tone_rel", "tone_neg_share", "tone_std", "finbert_net", "tone_neg",
               "tone_pos"],
    "C_person": ["role_*", "founder", "ceo_age", "tenure_years", "attention_share",
                 "views_ratio"],
    "D_specificity": ["z_company", "specificity"],
    "E_market": ["log_mcap", "vol_20d", "sigma_est", "car_m5_m1", "vix", "mkt_ret_j0",
                 "region_*", "sector_*"],
    "interactions": ["tone_x_attention", "tone_x_founder"],
}


# ---- configuration --------------------------------------------------------------------------


def load_params() -> dict:
    """Feature parameters (config/params/ml.yaml) plus the attention window of quant.yaml."""
    ml = yaml.safe_load((CONFIG_DIR / "params" / "ml.yaml").read_text(encoding="utf-8"))
    quant = yaml.safe_load((CONFIG_DIR / "params" / "quant.yaml").read_text(encoding="utf-8"))
    params = dict(ml["features"])
    params["attention_window"] = quant["attention"]["window_days"]
    params["attention_gap"] = quant["attention"]["gap_days"]
    return params


def load_companies() -> pd.DataFrame:
    """company_id, region, sector, market_index from config/universe.yaml (may be empty)."""
    raw = yaml.safe_load((CONFIG_DIR / "universe.yaml").read_text(encoding="utf-8")) or {}
    cols = ["company_id", "region", "sector", "market_index"]
    return pd.DataFrame(raw.get("companies") or [], columns=cols)[cols]


def person_page_id(person_id: str) -> str:
    """page_id of a person's Wikipedia page in `wiki_views` (convention of the fixtures)."""
    return person_id


def company_page_id(company_id: str) -> str:
    """page_id of a company's Wikipedia page in `wiki_views` (convention of the fixtures)."""
    return f"company_{company_id}"


def family_columns(columns, family: str) -> list[str]:
    """Columns of `columns` that belong to a family of FAMILIES (expands the `prefix_*`)."""
    out = []
    for pattern in FAMILIES[family]:
        if pattern.endswith("*"):
            out += [c for c in columns if c.startswith(pattern[:-1])]
        elif pattern in columns:
            out.append(pattern)
    return out


# ---- helpers --------------------------------------------------------------------------------


def attention_zscore(views: pd.Series, window: int, gap: int) -> pd.Series:
    """z-score of log(1 + views) against the `window` days ending `gap + 1` days before (§7.1)."""
    x = np.log1p(views.astype(float))
    ref = x.shift(gap + 1).rolling(window, min_periods=max(2, window // 3))
    sd = ref.std()
    return (x - ref.mean()) / sd.where(sd > 0)  # flat reference window: undefined (NaN)


EMPTY = pd.Series(dtype=float, index=pd.DatetimeIndex([], name="date"))


def _by_key(df: pd.DataFrame, key: str, column: str, keys=None) -> dict:
    """{key value: date-indexed series of `column`}, built once (first row kept per date)."""
    if keys is not None:
        df = df[df[key].isin(keys)]
    return {k: g.drop_duplicates("date").set_index("date")[column].sort_index()
            for k, g in df[[key, "date", column]].groupby(key, sort=False)}


def _value_at(series: pd.Series, date) -> float:
    return float(series.get(date, np.nan)) if len(series) else np.nan


def _before(series: pd.Series, date, n: int) -> pd.Series:
    """The last `n` values strictly before `date`."""
    return series[series.index < date].iloc[-n:]


def _window_mean(series: pd.Series, end, days: int) -> float:
    """Mean over the `days` calendar days strictly before `end`."""
    sel = series[(series.index >= end - days * DAY) & (series.index < end)]
    return float(sel.mean()) if len(sel) else np.nan


def _peak_days(z: pd.Series, date, threshold: float) -> int:
    """Consecutive days up to and including `date` with z above `threshold` (no future days)."""
    run = 0
    for value in z[z.index <= date].iloc[::-1]:
        if not value > threshold:
            break
        run += 1
    return run


def _one_hot(values: pd.Series, prefix: str, categories: list[str]) -> pd.DataFrame:
    cats = list(dict.fromkeys([*categories, "other"]))
    cleaned = values.fillna("other").astype(str)
    cleaned = cleaned.where(cleaned.isin(cats), "other")
    return pd.DataFrame(
        {f"{prefix}_{c}": (cleaned == c).astype(float) for c in cats}, index=values.index
    )


def _active_mandate(mandates: pd.DataFrame, person_id: str, company_id: str, date) -> dict:
    m = mandates[(mandates["person_id"] == person_id) & (mandates["company_id"] == company_id)]
    active = m[(m["start"] <= date) & (m["end"].isna() | (m["end"] >= date))]
    pick = active if len(active) else m
    if pick.empty:
        return {"role": "other", "founder": False, "start": pd.NaT, "birth_date": pd.NaT}
    return pick.sort_values("start").iloc[-1].to_dict()


def _years_between(start, end) -> float:
    """Years from `start` to `end` (NaN when `start` is unknown): age, tenure."""
    return (end - start).days / 365.25 if pd.notna(start) else np.nan


# ---- main computation -----------------------------------------------------------------------


def build_features(
    events: pd.DataFrame,
    panel: pd.DataFrame,
    prices: pd.DataFrame,
    market: pd.DataFrame,
    vix: pd.DataFrame,
    mandates: pd.DataFrame,
    trends_ratio: pd.DataFrame,
    wiki_views: pd.DataFrame,
    gdelt_daily: pd.DataFrame,
    headlines_tone: pd.DataFrame | None = None,
    companies: pd.DataFrame | None = None,
    params: dict | None = None,
) -> pd.DataFrame:
    """Return the `features` table: `event_id` plus one numeric column per feature."""
    p = params or load_params()
    companies = companies if companies is not None else load_companies()
    meta = companies.drop_duplicates("company_id").set_index("company_id")
    vix_s = vix.drop_duplicates("date").set_index("date")["vix"].sort_index()
    trends = trends_ratio.set_index(["person_id", "year"])["ratio_person_company"]
    has_finbert = headlines_tone is not None and len(headlines_tone) > 0
    finbert = (headlines_tone.set_index(["person_id", "date"])["finbert_net"] if has_finbert
               else pd.Series(dtype=float))

    # Index every input once by its key (no filtering or copy per event).
    persons, firms = events["person_id"].unique(), events["company_id"].unique()
    person_pages = [person_page_id(x) for x in persons]
    firm_pages = [company_page_id(x) for x in firms]
    views_by = _by_key(panel, "person_id", "views", persons)
    zwiki_by = _by_key(panel, "person_id", "z_wiki", persons)
    en_by = _by_key(wiki_views, "page_id", "views_en", person_pages)
    local_by = _by_key(wiki_views, "page_id", "views_local", person_pages)
    firm_views_by = _by_key(wiki_views, "page_id", "views_total", firm_pages)
    zfirm_by = {k: attention_zscore(v, p["attention_window"], p["attention_gap"])
                for k, v in firm_views_by.items()}
    px = prices[prices["company_id"].isin(firms)]
    ret_by = _by_key(px, "company_id", "ret")
    cap_by = {k: v.dropna() for k, v in _by_key(
        px.assign(mcap=px["close_adj"] * px["shares_out"]), "company_id", "mcap").items()}
    mkt_by = _by_key(market, "index_id", "ret")
    tone_std_by = _by_key(gdelt_daily, "person_id", "tone_std", persons)
    mandates_by = {k: g for k, g in mandates.groupby(["person_id", "company_id"])}
    no_mandate = mandates.iloc[0:0]

    rows = []
    for e in events.itertuples(index=False):
        d, j0, pid, cid = e.date_utc, e.j0, e.person_id, e.company_id
        views = views_by.get(pid, EMPTY)
        z_person = zwiki_by.get(pid, EMPTY)
        en = _value_at(en_by.get(person_page_id(pid), EMPTY), d)
        local = _value_at(local_by.get(person_page_id(pid), EMPTY), d)
        company_views = firm_views_by.get(company_page_id(cid), EMPTY)
        z_company = zfirm_by.get(company_page_id(cid), EMPTY)
        ret = ret_by.get(cid, EMPTY)
        cap = cap_by.get(cid, EMPTY)
        index_id = meta["market_index"].get(cid)
        mkt = mkt_by.get(index_id, EMPTY)
        mandate = _active_mandate(mandates_by.get((pid, cid), no_mandate), pid, cid, j0)
        last_cap = _before(cap, j0, 1)
        vix_known = vix_s[vix_s.index <= j0]
        company_mean = _window_mean(company_views, d, p["ratio_window_days"])
        zc = _value_at(z_company, d)

        rows.append({
            "event_id": e.event_id,
            # A. intensity
            "z_wiki": e.z_wiki,
            "z_news": e.z_news,
            "log_views": np.log1p(_value_at(views, d)),
            "log_articles": np.log1p(e.n_articles),
            "peak_days": float(_peak_days(z_person, d, p["peak_z"])),
            "local_en_ratio": local / en if en > 0 else np.nan,
            # B. tone
            "tone_rel": e.tone_rel,
            "tone_neg_share": e.tone_neg_share,
            "tone_std": _value_at(tone_std_by.get(pid, EMPTY), d),
            "finbert_net": float(finbert.get((pid, d), np.nan)),
            # C. person
            "role": mandate["role"],
            "founder": float(bool(mandate["founder"])),
            "ceo_age": _years_between(mandate.get("birth_date"), j0),
            "tenure_years": _years_between(mandate["start"], j0),
            "attention_share": float(trends.get((pid, j0.year - 1), np.nan)),
            "views_ratio": _window_mean(views, d, p["ratio_window_days"]) / company_mean
            if company_mean > 0 else np.nan,
            # D. specificity: does the shock really concern the person?
            "z_company": zc,
            "specificity": e.z_wiki - zc,
            # E. market context
            "log_mcap": np.log(last_cap.iloc[0]) if len(last_cap) else np.nan,
            "vol_20d": _before(ret, j0, p["vol_window"]).std(),
            "car_m5_m1": e.car_m5_m1,
            "vix": float(vix_known.iloc[-1]) if len(vix_known) else np.nan,
            "mkt_ret_j0": _value_at(mkt, j0),
            "region": meta["region"].get(cid),
            "sector": meta["sector"].get(cid),
        })

    out = pd.DataFrame(rows)
    out["tone_neg"] = np.maximum(0.0, -out["tone_rel"])
    out["tone_pos"] = np.maximum(0.0, out["tone_rel"])
    out["tone_x_attention"] = out["tone_rel"] * out["attention_share"]
    out["tone_x_founder"] = out["tone_rel"] * out["founder"]

    sectors = sorted(companies["sector"].dropna().unique().tolist())
    dummies = [
        _one_hot(out.pop("role"), "role", p["roles"]),
        _one_hot(out.pop("region"), "region", p["regions"]),
        _one_hot(out.pop("sector"), "sector", sectors),
    ]
    out = pd.concat([out, *dummies], axis=1)
    # Normal daily volatility (market-model residuals on [J-250, J-30]): pre-event, and the
    # scale of the standardised abnormal return used by V (MR3).
    from kpr.models.targets import event_sigma

    index_of = meta["market_index"].dropna().to_dict() if "market_index" in meta else {}
    out["sigma_est"] = event_sigma(events, prices, market, index_of).to_numpy()
    numeric = out.columns.drop("event_id")
    out[numeric] = out[numeric].astype(float)
    # A z-score against a flat reference window (zero spread, e.g. a page or a news feed that
    # was empty before the spike) is infinite in the inputs: undefined, so missing here.
    inf = np.isinf(out[numeric])
    if inf.any().any():
        log.info("infinite values set to missing: %s", inf.sum()[inf.sum() > 0].to_dict())
        out[numeric] = out[numeric].mask(inf)
    return out


# Columns each input needs (the full tables are large: wiki_views has ~700k rows).
COLUMNS = {
    "panel": ["person_id", "date", "views", "z_wiki"],
    "wiki_views": ["page_id", "date", "views_en", "views_local", "views_total"],
    "gdelt_daily": ["person_id", "date", "tone_std"],
    "prices": ["company_id", "date", "close_adj", "shares_out", "ret"],
}


def read_lean(name: str, filters: list | None = None) -> pd.DataFrame:
    """Read only the columns and rows `build_features` needs (memory-light).

    The producer validated the table when writing it; reading a subset skips that check.
    """
    from kpr.schemas import TABLES
    from kpr.utils.io import FIXTURES_DIR, table_path

    path = FIXTURES_DIR / TABLES[name].filename if use_fixtures() else table_path(name)
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist yet")
    return pd.read_parquet(path, columns=COLUMNS[name], filters=filters)


def load_inputs(events: pd.DataFrame, params: dict | None = None) -> dict[str, pd.DataFrame]:
    """Every table `build_features` needs, restricted to the events' persons, companies and
    dates: from the earliest shock day minus the longest look-back to the latest J0."""
    p = params or load_params()
    lookback = p["ratio_window_days"] + p["attention_window"] + p["attention_gap"] + 30
    start = pd.Timestamp(events["date_utc"].min()) - pd.DateOffset(days=lookback)
    end = pd.Timestamp(events["j0"].max())
    dates = [("date", ">=", start), ("date", "<=", end)]
    persons = sorted(events["person_id"].unique())
    firms = sorted(events["company_id"].unique())
    pages = [person_page_id(x) for x in persons] + [company_page_id(x) for x in firms]
    tables = {
        "panel": read_lean("panel", [("person_id", "in", persons), *dates]),
        "wiki_views": read_lean("wiki_views", [("page_id", "in", pages), *dates]),
        "gdelt_daily": read_lean("gdelt_daily", [("person_id", "in", persons), *dates]),
        "prices": read_lean("prices", [("company_id", "in", firms), *dates]),
        **{n: read_table(n) for n in ("market", "vix", "mandates", "trends_ratio")},
    }
    log.info("inputs: %s rows", {n: len(t) for n, t in tables.items()})
    return tables


def main(argv: list[str] | None = None) -> int:
    events = read_table("events")
    tables = load_inputs(events)
    try:
        tables["headlines_tone"] = read_table("headlines_tone")
    except FileNotFoundError:
        log.info("headlines_tone not available yet: finbert_net left empty (task M5)")
    features = build_features(events, **tables)
    missing = features.isna().mean().sort_values(ascending=False)
    log.info("missing share per feature (top 5): %s", missing.head().round(3).to_dict())
    if use_fixtures():
        log.info("fixture run: features not written")
        return 0
    path = write_table(features, "features")
    log.info("features: %d events x %d columns -> %s", *features.shape, path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
