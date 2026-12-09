"""Owner: data session. Task D13: writes docs/final/numbers/data.json.

Every figure quoted in docs/final/01_data_collection_and_sorting.md comes from here, read
from the real tables and logs, never typed by hand (docs/final/README.md). The result is one
flat JSON object whose keys are the placeholders of file 01 (``{{n_panel_rows}}`` ->
``"n_panel_rows"``) plus a ``_meta`` block. Shares are percentages rounded to one decimal
(keys ending in ``_pct``).

Sources: config/universe.yaml, config/persons.yaml, config/params/data.yaml, the interim
tables, processed/panel and processed/events (read only), raw/quality/ (selection log and
cleaning report), raw/*/_collection_log.jsonl, raw/fnspid/ (deduplication count) and
raw/gdelt/2022.parquet (the one-year BigQuery feasibility test, used by no study table).

Test period (2024-2025): only row counts are reported, never an outcome.

Usage: python scripts/data_final_numbers.py [--out PATH] [--no-feasibility]
"""

from __future__ import annotations

import argparse
import json
import math
import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from kpr.build import panel as P
from kpr.collect import earnings as EA
from kpr.collect import gdelt as G
from kpr.collect.common import CONFIG_DIR, load_params, load_persons, load_universe
from kpr.utils.io import data_dir, raw_dir, read_table
from kpr.utils.logging import get_logger

log = get_logger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = REPO_ROOT / "docs" / "final" / "numbers" / "data.json"
TEST_START = "2024-01-01"
TIB = 1024**4
EXTREME_HEADING = "Daily moves beyond ±40 % kept, to look at"


def pct(x: float) -> float | None:
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(100 * x, 1)


def _num(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if math.isnan(x) else float(x)
    if isinstance(x, (pd.Timestamp, date)):
        return pd.Timestamp(x).date().isoformat()
    return x


def last_log(source: str) -> dict:
    path = raw_dir(source) / "_collection_log.jsonl"
    if not path.exists():
        return {}
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return json.loads(lines[-1]) if lines else {}


def log_entries(source: str) -> list[dict]:
    path = raw_dir(source) / "_collection_log.jsonl"
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def log_day(source: str) -> str | None:
    t = last_log(source).get("time")
    return t[:10] if t else None


# ---- universe -------------------------------------------------------------------------------

def universe_numbers(universe: list[dict], prices: pd.DataFrame) -> dict:
    first = prices.dropna(subset=["close_adj"]).groupby("company_id")["date"].min()
    ids = [c["company_id"] for c in universe]
    return {
        "n_companies": len(universe),
        "n_companies_media": sum(c.get("group") == "media" for c in universe),
        "n_companies_control": sum(c.get("group") == "control" for c in universe),
        "n_companies_us": sum(c.get("region") == "US" for c in universe),
        "n_companies_eu": sum(c.get("region") == "EU" for c in universe),
        "n_companies_late_listing": int((first.reindex(ids) > pd.Timestamp("2015-01-01")).sum()),
    }


# ---- selection funnel (dossier §4.4) --------------------------------------------------------

def funnel_numbers(persons: list[dict], selection: pd.DataFrame, region: dict[str, str],
                   params: dict, events: pd.DataFrame | None) -> dict:
    sel = params["selection"]
    candidates = sorted({p["person_id"] for p in persons})
    selected = set(selection.loc[selection["selected"], "person_id"])
    removed = selection[~selection["selected"]]
    exempt = selection["reason"].fillna("").str.startswith("exempt")
    company = {}
    for p in persons:  # region of the first listed mandate
        company.setdefault(p["person_id"], p["company_id"])
    removed_region = removed["person_id"].map(company).map(region)
    out = {
        "n_candidate_persons": len(candidates),
        "n_candidate_mandates": len(persons),
        "n_mandates_checked_manual": sum(str(p.get("source_check", "")).startswith("manual")
                                         for p in persons),
        "param_min_trends_ratio": sel["min_trends_ratio"],
        "param_use_trends_filter": "on" if sel.get("use_trends_filter", True) else "off",
        "n_after_trends": len(candidates),
        "n_removed_trends": 0,
        "param_min_median_views": sel["min_median_daily_views"],
        "n_after_views": len(selected),
        "n_removed_views": len(removed),
        "n_views_exempt": int(exempt.sum()),
        "n_removed_views_no_data": int(removed["median_views"].isna().sum()),
        "n_removed_views_eu": int((removed_region == "EU").sum()),
        "n_removed_views_us": int((removed_region == "US").sum()),
        "param_min_shocks": sel["min_usable_shocks"],
        "n_after_shocks": len(selected),
        "n_removed_shocks": 0,
        "n_removed_manual": 0,
        "n_persons_final": len(selected),
    }
    if events is not None:
        kept = events[~events["excluded"].astype(bool)]
        per = kept.groupby("person_id").size().reindex(sorted(selected)).fillna(0)
        out["n_final_with_min_shocks"] = int((per >= sel["min_usable_shocks"]).sum())
        out["n_final_below_min_shocks"] = int((per < sel["min_usable_shocks"]).sum())
    return out


def people_numbers(persons: list[dict], final: set[str], start: str, end: str) -> dict:
    spans = P.mandate_spans(persons, start, end)
    in_period = {(r.person_id, r.company_id, r.start) for r in spans.itertuples()}
    roles: dict[str, set[str]] = {}
    founders, births = set(), set()
    for p in persons:
        pid = p["person_id"]
        if pid not in final:
            continue
        s = max(pd.Timestamp(str(p["start"])), pd.Timestamp(start))
        if (pid, p["company_id"], s) in in_period:
            roles.setdefault(p["role"], set()).add(pid)
        if p.get("founder"):
            founders.add(pid)
        if p.get("birth_date"):
            births.add(pid)
    return {f"n_role_{r.lower()}": len(roles.get(r, set()))
            for r in ("CEO", "CFO", "chair", "other")} | {
        "n_founders": len(founders), "n_birth_date_known": len(births)}


# ---- sources --------------------------------------------------------------------------------

def table_numbers(tables: dict[str, pd.DataFrame]) -> dict:
    out = {}
    for name, df in tables.items():
        out[f"rows_{name}"] = len(df)
        col = "date" if "date" in df.columns else ("year" if "year" in df.columns else None)
        if col == "date" and len(df):
            out[f"first_{name}"] = df["date"].min()
            out[f"last_{name}"] = df["date"].max()
    return out


def source_days() -> dict:
    return {
        "date_wiki_views": log_day("wikipedia_pageviews"),
        "date_gdelt_daily": log_day("gdelt_daily"),
        "date_fnspid": log_day("fnspid"),
        "date_prices": log_day("yfinance"),
        "date_wikidata": log_day("wikidata"),
        "date_earnings": log_day("earnings"),
        "date_trends": log_day("google_trends"),
    }


# ---- cleaning -------------------------------------------------------------------------------

def report_count(text: str, heading: str) -> int | None:
    m = re.search(rf"^## {re.escape(heading)}: (\d+)", text, flags=re.M)
    return int(m.group(1)) if m else None


def fnspid_duplicates() -> int | None:
    d = raw_dir("fnspid")
    parts = [d / "subset_All_external.parquet", d / "subset_nasdaq_exteral_data.parquet"]
    if not all(p.exists() for p in parts) or not (d / "subset.parquet").exists():
        return None
    import pyarrow.parquet as pq

    before = sum(pq.ParquetFile(p).metadata.num_rows for p in parts)
    return before - pq.ParquetFile(d / "subset.parquet").metadata.num_rows


def cleaning_numbers(panel: pd.DataFrame, gdelt: pd.DataFrame, earnings: pd.DataFrame,
                     report: str, params: dict) -> dict:
    min_tone = params["gdelt"]["min_articles_for_tone"]
    manual = ~earnings["source"].str.startswith("edgar")
    return {
        "n_missing_views": int(panel["views"].isna().sum()),
        "share_missing_views_pct": pct(panel["views"].isna().mean()),
        "n_bot_spikes": report_count(report, "Robot spikes set to missing"),
        "n_impossible_returns": report_count(report, "Impossible returns set to missing"),
        "n_extreme_returns_checked": report_count(report, EXTREME_HEADING),
        "n_duplicate_articles": fnspid_duplicates(),
        "param_min_articles_for_tone": min_tone,
        "n_low_article_days": int(((gdelt["n_articles"] > 0)
                                   & (gdelt["n_articles"] < min_tone)).sum()),
        "n_earnings_manual": int(manual.sum()),
        "n_earnings_edgar": int((~manual).sum()),
        "n_earnings_yfinance": int((earnings["source"] == "yfinance").sum()),
        "n_earnings_company_pages": int(earnings["source"].isin(["company_calendar",
                                                                 "manual"]).sum()),
    }


def earnings_numbers(earnings: pd.DataFrame, universe: list[dict], end: str) -> dict:
    odd = EA.incomplete_years(earnings, universe, end)
    region = {c["company_id"]: c["region"] for c in universe}
    over = odd[odd["releases"].astype(int) > odd["company_id"].map(
        lambda c: EA.EXPECTED[region[c]][1])]
    under = odd[~odd.index.isin(over.index)]
    eu = [c["company_id"] for c in universe if c["region"] == "EU"]
    per = earnings.groupby("company_id").size()
    return {
        "rows_earnings": len(earnings),
        "n_earnings_companies": int(earnings["company_id"].nunique()),
        "n_earnings_eu_companies": len(eu),
        "n_earnings_eu_min_releases": int(per.reindex(eu).fillna(0).min()),
        "n_earnings_incomplete_years": len(odd),
        "n_earnings_overcount_years": len(over),
        "earnings_overcount_companies": ", ".join(sorted(set(over["company_id"]),
                                                         key=list(over["company_id"]).index)),
        "n_earnings_undercount_years": len(under),
        "n_earnings_undercount_eu_years": int(under["company_id"].isin(eu).sum()),
    }


# ---- news and panel ---------------------------------------------------------------------------

def news_numbers(panel: pd.DataFrame, gdelt: pd.DataFrame, params: dict) -> dict:
    news = params.get("news", {})
    with_titles = gdelt[gdelt["n_articles"] > 0]
    late = panel[panel["date"] >= TEST_START]
    return {
        "news_first": with_titles["date"].min() if len(with_titles) else None,
        "news_last": with_titles["date"].max() if len(with_titles) else None,
        "n_persons_with_news": int(with_titles["person_id"].nunique()),
        "share_panel_with_article_pct": pct((panel["n_articles"] > 0).mean()),
        "param_doc_api_start": news.get("doc_api_start"),
        "param_source_break_days": news.get("source_break_blackout_days"),
        "share_z_news_pct": pct(panel["z_news"].notna().mean()),
        "share_z_news_2024_2025_pct": pct(late["z_news"].notna().mean()),
        "share_tone_rel_pct": pct(panel["tone_rel"].notna().mean()),
        "gdelt_daily_source": last_log("gdelt_daily").get("sources"),
    }


def panel_numbers(panel: pd.DataFrame) -> dict:
    complete = panel[["views", "z_wiki", "ret", "tone_rel"]].notna().all(axis=1)
    attention_return = panel[["views", "z_wiki", "ret"]].notna().all(axis=1)
    test = panel[panel["date"] >= TEST_START]
    return {
        "n_panel_rows": len(panel),
        "n_panel_persons": int(panel["person_id"].nunique()),
        "n_panel_companies": int(panel["company_id"].nunique()),
        "n_trading_days": int(panel["date"].nunique()),
        "panel_first": panel["date"].min(),
        "panel_last": panel["date"].max(),
        "share_views_pct": pct(panel["views"].notna().mean()),
        "share_z_wiki_pct": pct(panel["z_wiki"].notna().mean()),
        "share_ret_pct": pct(panel["ret"].notna().mean()),
        "share_panel_complete_pct": pct(complete.mean()),
        "share_panel_attention_return_pct": pct(attention_return.mean()),
        "n_earnings_window_sessions": int(panel["earnings_window"].sum()),
        "share_earnings_window_pct": pct(panel["earnings_window"].mean()),
        "n_panel_rows_test": len(test),
        "n_panel_persons_test": int(test["person_id"].nunique()),
    }


# ---- GDELT through BigQuery: one-year feasibility test (2022) ---------------------------------

def feasibility_numbers(events: pd.DataFrame | None, tone_coverage: bool = True) -> dict:
    path = raw_dir("gdelt") / "2022.parquet"
    if not path.exists():
        return {}
    raw = G.read_raw_year(path)
    entry = next((e for e in reversed(log_entries("gdelt")) if e.get("year") == 2022), {})
    dry = next((e for e in reversed(log_entries("gdelt"))
                if e.get("kind") == "dry_run_years"), {})
    quota = load_params()["gdelt"].get("free_quota_tib", 1.0) * TIB
    billed = entry.get("bytes_billed")
    out = {
        "gdelt_total_gb": round(dry["total_bytes"] / 1e9, 1) if dry else None,
        "gdelt_total_share_quota_pct": pct(dry["total_bytes"] / quota) if dry else None,
        "gdelt2022_gb": round(billed / 1e9, 2) if billed else None,
        "gdelt2022_share_quota_pct": pct(billed / quota) if billed else None,
        "gdelt2022_rows": len(raw),
        "gdelt2022_persons": int(raw["person_id"].nunique()),
    }
    if dry and billed:
        out["gdelt_remaining_gb"] = round((dry["total_bytes"] - billed) / 1e9, 1)
    if events is not None:
        kept = events[~events["excluded"].astype(bool)].copy()
        kept["day"] = pd.to_datetime(kept["date_utc"]).dt.tz_localize(None).dt.normalize()
        kept = kept[kept["day"].dt.year == 2022]
        art = raw.set_index(["person_id", "date"])["n_articles"]
        n = pd.Series([art.get((r.person_id, r.day), 0) for r in kept.itertuples()],
                      dtype=float)
        out |= {"gdelt2022_kept_shocks": len(kept),
                "gdelt2022_shocks_with_articles": int((n > 0).sum()),
                "gdelt2022_shocks_tone_ready": int((n >= 3).sum())}
    if tone_coverage:
        out["gdelt2022_tone_rel_pct"] = scratch_tone_coverage(raw)
    return out


def scratch_tone_coverage(raw: pd.DataFrame) -> float | None:
    """tone_rel coverage of the 2022 panel if gdelt_daily came from the 2022 query, from
    2022-04-01 (the 90-day tone reference is complete); built in memory, nothing written."""
    params = load_params()
    sel = params["selection"]
    persons = load_persons()
    pids = sorted({p["person_id"] for p in persons})
    daily = G.build_daily(raw, pids, "2022-01-01", "2022-12-31",
                          params["gdelt"]["min_articles_for_tone"])
    wiki = read_table("wiki_views")
    full = P.mandate_spans(persons, params["period"]["start"], params["period"]["end"])
    selection = P.select_persons(full, wiki, None, sel["min_median_daily_views"],
                                 sel["min_trends_ratio"], sel.get("views_filter_exempt") or ())
    spans = P.mandate_spans(persons, "2022-01-01", "2022-12-31")
    spans = spans[spans["person_id"].isin(selection.loc[selection["selected"], "person_id"])]
    quant = yaml.safe_load((CONFIG_DIR / "params" / "quant.yaml").read_text(encoding="utf-8"))
    k = int(quant["filters"]["earnings_window_sessions"])
    exchanges = {c["company_id"]: c["exchange"] for c in load_universe()}
    pan = P.build_panel(spans, wiki, daily, read_table("prices"), read_table("vix"),
                        read_table("earnings"), exchanges, "2021-09-01", "2022-12-31", k)
    pan = pan[pan["date"] >= "2022-04-01"]
    return pct(pan["tone_rel"].notna().mean()) if len(pan) else None


# ---- main -------------------------------------------------------------------------------------

def collect(feasibility: bool = True) -> dict:
    params = load_params()
    start, end = params["period"]["start"], params["period"]["end"]
    universe, persons = load_universe(), load_persons()
    names = ("wiki_views", "gdelt_daily", "prices", "market", "vix", "mandates", "earnings",
             "trends_ratio", "headlines", "ff_factors")
    tables = {n: read_table(n) for n in names}
    panel = read_table("panel")
    try:
        events = read_table("events", validate_schema=False)
    except FileNotFoundError:
        events = None
    selection = pd.read_csv(raw_dir("quality") / "selection.csv")
    selection["selected"] = selection["selected"].astype(str).str.lower().eq("true")
    report_path = raw_dir("quality") / "quality_report.md"
    report = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    region = {c["company_id"]: c["region"] for c in universe}
    final = set(selection.loc[selection["selected"], "person_id"])

    numbers: dict = {}
    numbers |= universe_numbers(universe, tables["prices"])
    numbers |= funnel_numbers(persons, selection, region, params, events)
    numbers |= people_numbers(persons, final, start, end)
    numbers |= table_numbers(tables)
    numbers |= source_days()
    numbers |= cleaning_numbers(panel, tables["gdelt_daily"], tables["earnings"], report, params)
    numbers |= earnings_numbers(tables["earnings"], universe, end)
    numbers |= news_numbers(panel, tables["gdelt_daily"], params)
    numbers |= panel_numbers(panel)
    numbers |= feasibility_numbers(events, tone_coverage=feasibility)
    numbers = {k: _num(v) for k, v in numbers.items()}
    numbers["_meta"] = {"written": pd.Timestamp.now().isoformat(timespec="seconds"),
                        "data_dir": str(data_dir()), "script": "scripts/data_final_numbers.py"}
    return numbers


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="data_final_numbers")
    parser.add_argument("--out", type=Path, help="default: docs/final/numbers/data.json")
    parser.add_argument("--no-feasibility", action="store_true",
                        help="skip the in-memory 2022 tone build (slow)")
    args = parser.parse_args(argv)
    numbers = collect(feasibility=not args.no_feasibility)
    out = args.out or DEFAULT_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(numbers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.info("wrote %s (%d numbers)", out, len(numbers) - 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
