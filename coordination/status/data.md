# Status: data
Updated: 2026-12-08 20:10
Current: Nvidia 2026 case files (Q12 request) done, branch data/case-nvidia, PR open.
  DR1 paused (GDELT DOC): no new request since 2026-11-29 00:49, waiting for the user's
  choice of tone source; not to be restarted before.

NVIDIA CASE FILES (for quant, Q12): KPR_DATA_DIR/interim/case_nvidia/, outside the study
  tables, last complete day 2026-12-07 (rerun: python -m kpr.collect.case_nvidia).
  views_2026 (jensen_huang, 2025-01-01 ..), prices_2025_2026 (NVDA, AMD, INTC, ASML,
  2024-06-03 ..), market_2025_2026 (^GSPC, ^STOXX, ^SPXEW = S&P 500 Equal Weight, XMAG =
  ex-Mag 7). ^SPXEW recommended for the case: NVDA is ~10 % of ^GSPC (on 2026-11-23 NVDA
  +27.4 %, ^GSPC +4.6 %, ^SPXEW +2.6 %). Details: decisions/data/2026-12-08-case-nvidia.md.
PANEL (merged #83): processed/panel/panel.parquet, written 2026-12-08 19:20, 133,806 rows,
  70 persons (Pouyanne, Brian Armstrong added), 44 companies, 2014-01-02 .. 2025-12-31.
  Coverage: views 87.1 %, z_wiki 86.1 %, ret 90.2 %, z_news 18.1 %, tone_rel 0 %.
  Pageviews before a page exists are missing, not 0 (Niccol: naive score missing).
  Still no tone: H2 and S-/S+ in H5 need signed events.
  Details: decisions/data/2026-12-08-panel-rebuild.md.
KERING EARNINGS (merged #86): 49 releases 2014-2025; earnings 2,467 dates, 60 companies.
PLACEBO PANEL (Q8): interim/placebo/unrelated_panel.parquet, 66,050 rows, 25 celebrities.
HEADLINES (MR2): 540 FNSPID titles, 34 persons, 2015-08-09 .. 2023-12-08; none yet for
  Pouyanne or Armstrong (DR2 to redo after quant's new events).
Other tables (interim/): prices 170,550; market 6,029; vix 3,018; wiki_views 717,519;
  gdelt_daily 493,020 (FNSPID, to 2023-12-31); trends_ratio 1,547; earnings 2,467;
  mandates 149; ff_factors 6,149.
Done: D1-D12, D14 merged; DR1 config (#55) and network-error fix (#75); DR2 (#59);
  DR3 (#56, #58, #62, #63); views-filter exemption (#74); panel rebuild (#83); Kering
  earnings (#86); status (#88). Open: Nvidia case files.
Blocked: DR1 (GDELT DOC 2017-2025, tone) waits for the user's choice of tone source.
Needs from others: user: tone source for DR1, then go or no-go for GDELT DOC article titles
  (artlist). quant: rewrite events on the rebuilt panel; choose the case's market index.
Next: after the tone decision: DR1, gdelt_daily, clean, panel, coverage here. Headlines for
  the new events (DR2 rerun) once quant rewrites events. D13 (docs/final/01) in week 4.
