# Status: data
Updated: 2026-11-29 22:50
Current: DR1 GDELT DOC 2017-2025 running in the background (blocked, retried every 2 h); DR2 headlines written (PR open); DR3 aliases and MCD/CMG/UNH (PRs #56, #58)

HEADLINES READY (for ml, MR2): headlines table written 2026-11-29 22:43, 540 titles, 34
  persons, FNSPID only (2015-08-09 .. 2023-12-08). 119 of 1,568 kept events have a title in
  their window, none in test. Details: decisions/data/2026-11-29-headlines-real.md.

PANEL READY: processed/panel/panel.parquet in KPR_DATA_DIR, written 2026-11-29 13:50,
  127,923 rows, 68 persons, 42 companies, 2014-01-02 .. 2025-12-31 (sessions from Q1).
  Coverage: views 88 %, z_wiki 87 %, ret 91 %, z_news 19 %, tone_rel 0 %.
  WARNING for quant and ml: news comes from FNSPID titles only (2014-2023, no tone);
  2024-2025 has no news yet (GDELT DOC API blocked this machine, collection to resume).
  News-confirmed rule: only 37 days (now a robustness check; main sample attention-only, §12). Details:
  decisions/data/2026-11-29-panel-real.md and decisions/data/2026-11-28-news-sources.md.
Other tables (interim/): prices 170,550; market 6,029; vix 3,018; wiki_views 717,519;
  gdelt_daily 493,020 (to 2023-12-31); trends_ratio 1,547; earnings 2,418; mandates 149;
  ff_factors 6,149.
Done: D1-D11, D12 code, D14 merged; mandate check and EU earnings merged; DR1 config (#55);
  DR2 headlines on the real events (PR open); DR3 aliases (#56), MCD/CMG/UNH (#58)
Blocked: GDELT DOC API answers 429 to this machine (last try 2026-11-29 22:42); DR1 retries
  at most every 2 hours from its cache (about 1,200 requests, ~5 h once it answers).
Needs from others: user: go or no-go for GDELT DOC article titles (artlist, ~1,450 requests
  after DR1) to give headlines to 2017-2025 events; Kering earnings dates (team).
Next: DR3 rest (unrelated-celebrities panel, flat-window z answer); when DR1 completes:
  gdelt_daily, clean, panel, new coverage here.