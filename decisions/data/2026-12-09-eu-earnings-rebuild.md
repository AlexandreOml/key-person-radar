Date: 2026-12-09
Session: data
Decision: rebuild the earnings table and the panel with the new European earnings dates (last
data step before the freeze, planning session's go), no GDELT and no tone
- Inputs: config/earnings_manual.csv as merged in main: OR, RNO, SU, UBI, ULVR (#93, rows by
  AlexandreOml), BN, NESN, FCA (#96), Kering restored (#98, 49 dates of #86).
- earnings (2026-12-08 23:59): 2,807 dates for 60 companies (2,467 before):
  BN 1 -> 48, NESN 1 -> 48, OR 2 -> 48, RNO 1 -> 50, STLAM 30 -> 49, SU 3 -> 48, UBI 5 -> 48,
  ULVR 4 -> 48 (KER 49, unchanged). No European company-year is incomplete any more; the
  15 flagged company-years are US over-counts (TSLA 2015-2025, HOOD 2023-2024, MSTR 2025,
  XOM 2015), unchanged.
- panel (2026-12-08 23:59:57), same settings as #83: 133,806 rows, 70 persons, 44 companies,
  2014-01-02 .. 2025-12-31; selection unchanged. Only earnings_window differs: 162 sessions
  newly flagged, none unflagged (5,868 -> 6,030 flagged sessions, 4.5 %): RNO / Carlos Ghosn
  60, ULVR / Paul Polman 48, STLAM / Sergio Marchionne 39, NESN / Laurent Freixe and Philipp
  Navratil 15. Views, z_wiki, n_articles, z_news, tone_rel, ret and vix are identical.
  Coverage unchanged: views 87.1 %, z_wiki 86.1 %, ret 90.2 %, z_news 18.1 %, tone_rel 0 %.
- Fix needed first (kpr.build.panel): the news source break was skipped whenever a yearly
  file existed in raw/gdelt/, so the cached 2022 test year would have removed the 2017-01-01
  break although gdelt_daily still comes from FNSPID. The panel now reads the provenance of
  gdelt_daily in its own collection log; the break stays, as in #83.
Why: dossier §5.6, §7.4 (earnings days excluded from the shock sample), §6.6.
