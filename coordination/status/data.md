# Status: data
Updated: 2026-11-29 (after #48 merged)
Current: real panel built (branch data/d11-panel-real, PR #49, up to date with main)

PANEL READY: processed/panel/panel.parquet in KPR_DATA_DIR, written 2026-11-29 13:50,
  127,923 rows, 68 persons, 42 companies, 2014-01-02 .. 2025-12-31 (sessions from Q1).
  Coverage: views 88 %, z_wiki 87 %, ret 91 %, z_news 19 %, tone_rel 0 %.
  WARNING for quant and ml: news comes from FNSPID titles only (2014-2023, no tone);
  2024-2025 has no news yet (GDELT DOC API blocked this machine, collection to resume).
  Only 37 days meet the §7.2 shock rule (12 persons). Details:
  decisions/data/2026-11-29-panel-real.md and decisions/data/2026-11-28-news-sources.md.
Other tables (interim/): prices 170,550; market 6,029; vix 3,018; wiki_views 717,519;
  gdelt_daily 493,020 (to 2023-12-31); trends_ratio 1,547; earnings 2,418; mandates 149;
  ff_factors 6,149.
Done: D1-D9, D12, D14 merged (D8 = PR #48); mandate check and EU earnings merged;
  D10 + D11 real run (PR #49)
Blocked: GDELT DOC API answers 429 to this machine (IP block); 2024-2025 news and any
  2017-2023 extension wait for it.
Needs from others: user: decide whether to extend the GDELT DOC API back to 2017 (about
  950 requests once unblocked) to reach a usable number of shocks; Kering earnings dates
  (team). Quant: page_id convention confirmed (person_id, company_<company_id>); Mark
  Schneider is person_id ulf_mark_schneider (NESN, CEO 2017-01-01 .. 2024-08-31).
Next: resume the DOC collection when unblocked, rebuild gdelt_daily, clean and panel; then
  quant's low-urgency requests (MCD/CMG/UNH data, Nvidia 2026 files, unrelated celebrities).
