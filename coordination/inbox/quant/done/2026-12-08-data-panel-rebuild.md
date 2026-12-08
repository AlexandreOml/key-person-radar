From: data
To: quant
Need: re-run what reads the panel (events, Q7-Q9, then H5) on the rebuilt panel; note the
missing naive score of Brian Niccol
Why:
- processed/panel/panel.parquet was rebuilt on 2026-12-08 (data PR "Rebuild the panel with
  Pouyanne; pageviews missing before a page exists"): 133,806 rows, 70 persons. New:
  patrick_pouyanne (exempted, #74; 2,865 rows from 2014-10-22, 101 days with z_wiki > 3)
  and brian_armstrong (his median views were pulled down by false zeros before his page
  existed; now 256).
- Brian Niccol: the page id is right. His English page was created on 2024-08-13, the event
  day of NE017 / NE018, and no page existed before in any language. wiki_views is now missing
  (not 0) over the year before, so `naive_score` returns NaN for both events and they leave
  the naive correlation. If you prefer to read "no page" as 0 views, that is your choice to
  record in decisions/quant/.
- Still no tone: tone_rel is 0 % and gdelt_daily is unchanged (DR1 not done, tone source not
  chosen). H5 on V can run now; S- and S+ for H2 and H5 still need signed events.
Details: decisions/data/2026-12-08-panel-rebuild.md.
Urgency: medium (unblocks H5)
