"""Panel of unrelated celebrities for the "personnes sans lien" placebo.

Owner: data session. Task DR3 (PARALLEL_SESSIONS.md §12.1), quant's request of 2026-11-27.
Dossier §11.3 (placebo: attention shocks of people with no corporate role should not move
our companies' prices).

- 25 athletes, actors and musicians, chosen before looking at their data, with no executive,
  board or founder role in a listed company (people who run their own brands or funds, such
  as Rihanna, Serena Williams or Kim Kardashian, are left out).
- Pageviews of their English Wikipedia page (same API and cache as kpr.collect.wiki), z_wiki
  as in the panel (kpr.build.panel.attention_z, same windows), on NYSE sessions with the
  panel's UTC-day-to-session rule.
- Columns of the `panel` table: company_id = "NONE", ret missing, earnings_window False, vix
  from the `vix` table. There is no news source for these people yet (FNSPID is financial
  news, GDELT DOC is blocked), so n_articles = 0 and z_news / tone_rel are missing, as in a
  panel built without gdelt_daily; the placebo therefore uses attention-only shocks, like the
  main sample.
- Written to interim/placebo/unrelated_panel.parquet (not a frozen table).

Usage: python -m kpr.collect.unrelated
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from kpr.build.panel import collapse_to_sessions, person_daily, sessions_for
from kpr.collect.common import append_collection_log, http_session, load_params
from kpr.collect.wiki import API_START, page_views
from kpr.schemas import validate
from kpr.utils.io import data_dir, read_table
from kpr.utils.logging import get_logger

log = get_logger(__name__)

CELEBRITIES = {
    # athletes
    "lionel_messi": "Lionel_Messi",
    "roger_federer": "Roger_Federer",
    "rafael_nadal": "Rafael_Nadal",
    "novak_djokovic": "Novak_Djokovic",
    "usain_bolt": "Usain_Bolt",
    "simone_biles": "Simone_Biles",
    "lewis_hamilton": "Lewis_Hamilton",
    "stephen_curry": "Stephen_Curry",
    "kylian_mbappe": "Kylian_Mbappé",
    "naomi_osaka": "Naomi_Osaka",
    "michael_phelps": "Michael_Phelps",
    # actors
    "meryl_streep": "Meryl_Streep",
    "tom_hanks": "Tom_Hanks",
    "leonardo_dicaprio": "Leonardo_DiCaprio",
    "keanu_reeves": "Keanu_Reeves",
    "natalie_portman": "Natalie_Portman",
    "denzel_washington": "Denzel_Washington",
    "cate_blanchett": "Cate_Blanchett",
    "emma_stone": "Emma_Stone",
    "daniel_craig": "Daniel_Craig",
    # musicians
    "adele": "Adele",
    "ed_sheeran": "Ed_Sheeran",
    "billie_eilish": "Billie_Eilish",
    "bruno_mars": "Bruno_Mars",
    "paul_mccartney": "Paul_McCartney",
}
COLUMNS = ["person_id", "date", "company_id", "views", "z_wiki", "n_articles", "z_news",
           "tone_rel", "ret", "earnings_window", "vix"]


def build(views: dict[str, pd.Series], vix: pd.DataFrame, sessions: pd.DatetimeIndex,
          start: str, end: str) -> pd.DataFrame:
    vix_s = vix.set_index("date")["vix"].sort_index()
    frames = []
    for pid, v in views.items():
        panel = collapse_to_sessions(person_daily(v, None, start, end), sessions)
        frames.append(pd.DataFrame({
            "person_id": pid, "date": panel.index, "company_id": "NONE",
            "views": panel["views"].values, "z_wiki": panel["z_wiki"].values,
            "n_articles": np.zeros(len(panel), dtype="int64"),
            "z_news": np.nan, "tone_rel": np.nan, "ret": np.nan, "earnings_window": False,
            "vix": vix_s.reindex(vix_s.index.union(panel.index)).ffill()
            .reindex(panel.index).values}))
    out = pd.concat(frames, ignore_index=True)[COLUMNS]
    return out.sort_values(["person_id", "date"]).reset_index(drop=True)


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(prog="kpr.collect.unrelated").parse_args(argv)
    period = load_params()["period"]
    start, end = max(API_START, period["start"]), period["end"]
    session = http_session()
    views = {pid: page_views(session, "en", [title], start, end)
             for pid, title in CELEBRITIES.items()}
    vix = read_table("vix")
    sessions = sessions_for("XNYS", start, end, pd.DatetimeIndex(vix["date"]))
    panel = build(views, vix, sessions, start, end)
    validate(panel, "panel")
    out = data_dir() / "interim" / "placebo"
    out.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(out / "unrelated_panel.parquet", index=False)
    append_collection_log("unrelated_celebrities", rows=len(panel),
                          persons=panel["person_id"].nunique())
    log.info("unrelated panel: %d rows, %d persons, %s .. %s, z_wiki > 3 on %d sessions -> %s",
             len(panel), panel["person_id"].nunique(), panel["date"].min().date(),
             panel["date"].max().date(), int((panel["z_wiki"] > 3).sum()), out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
