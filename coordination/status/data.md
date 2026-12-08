# Status: data
Updated: 2026-12-08 19:40
Current: nothing running. Two PRs open: panel rebuild (#83) and Kering earnings (#86).
  DR1 paused (GDELT DOC): no new request since 2026-11-29 00:49, waiting for the user's
  choice of tone source; not to be restarted before.

PANEL REBUILT (for quant: H5 can run; PR #83 explains the change): processed/panel/panel.parquet,
  written 2026-12-08 19:20, 133,806 rows, 70 persons, 44 companies, 2014-01-02 .. 2025-12-31.
  Coverage: views 87.1 %, z_wiki 86.1 %, ret 90.2 %, z_news 18.1 %, tone_rel 0 %.
  New: patrick_pouyanne (exempt from the views filter, #74; 2,865 rows from 2014-10-22,
  101 days with z_wiki > 3) and brian_armstrong (his median was pulled down by false zeros).
  Pageviews before a page exists are now missing, not 0 (59,383 page-days, 55 pages).
  Brian Niccol: his page was created on 2024-08-13 (event day of NE017/NE018), so his naive
  score is missing, not 0. Still no tone: H2 and S-/S+ in H5 need signed events.
  The data store already holds this panel, although #83 is not merged yet.
  Details: decisions/data/2026-12-08-panel-rebuild.md.
KERING EARNINGS (PR #86): 49 releases 2014-2025 from Kering's own press releases (AMF
  archive info-financiere.fr + archived kering.com PDFs). earnings: 2,467 dates, 60
  companies. Panel: only Pinault's earnings_window changes (144 sessions).
  Details: decisions/data/2026-12-08-kering-earnings.md.
PLACEBO PANEL (Q8): interim/placebo/unrelated_panel.parquet, 66,050 rows, 25 celebrities.
HEADLINES (MR2): 540 FNSPID titles, 34 persons, 2015-08-09 .. 2023-12-08; none yet for
  Pouyanne or Armstrong (headlines follow quant's events: DR2 to redo after the new events).
Other tables (interim/): prices 170,550; market 6,029; vix 3,018; wiki_views 717,519;
  gdelt_daily 493,020 (FNSPID, to 2023-12-31); trends_ratio 1,547; earnings 2,467;
  mandates 149; ff_factors 6,149.
Done: D1-D12, D14 merged; DR1 config (#55) and network-error fix (#75); DR2 (#59);
  DR3 (#56, #58, #62, #63); views-filter exemption (#74). Open: #83, #86.
Blocked: DR1 (GDELT DOC 2017-2025, tone) waits for the user's choice of tone source.
Needs from others: user: tone source for DR1, then go or no-go for GDELT DOC article titles
  (artlist); merge #83 and #86. quant: rewrite events on the rebuilt panel (inbox notes).
Next: after the tone decision: DR1, gdelt_daily, clean, panel, coverage here. Headlines for
  the new events (DR2 rerun) once quant rewrites events. Nvidia 2026 case files (Q12) on
  request, week 4. D13 (docs/final/01) in week 4.
