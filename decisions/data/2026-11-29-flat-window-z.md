# Flat reference window: z-score with a scale floor (DR3)

Date: 2026-11-29. Session: data. Asked by quant on PR #34 and in its status: 7 of the 26 news-confirmed shocks had z_news = +inf.

**Problem.** `kpr.build.panel.attention_z` divided by the standard deviation of the
reference window (t-65 .. t-6). When that window is constant, typically 60 days without any
article, the standard deviation is 0. The next day with articles then gets z = +inf. inf
passes every threshold but breaks means, regressions and the ml features.

**Options measured on the real data** (wiki_views, gdelt_daily of 2026-11-29):

| | z_wiki > 3 | z_news > 3 | +inf left |
| --- | --- | --- | --- |
| no floor (before) | 17,982 | 1,298 | 175 wiki, 649 news |
| floor 0.10 | 17,722 (-1.4 %) | 1,298 (same) | 0 |
| floor 0.25 | 13,546 (-25 %) | 225 | 0 |
| NaN on a flat window | -175 | -649 | 0 |

**Decision: floor the standard deviation at 0.1 (log1p units), `SCALE_FLOOR` in
`kpr.build.panel`.**
- The z-score stays finite and keeps the order of the days. Three articles after 60 empty
  days give z = log1p(3) / 0.1 = 13.9, still far above every threshold.
- It changes almost nothing else: 1.4 % of the z_wiki > 3 days, and no z_news > 3 day.
- 0.25 would remove a quarter of the Wikipedia shocks of stable pages. NaN would drop real
  first-coverage shocks, which are exactly the ones the study wants.
- A window that is flat **and** a day that equals it (0/0) stays missing, as before.

**Effect.** z_wiki (panel) and z_company (quant's `events.attention_z` delegates to this
function) change on the same days, so the definition stays shared. The panel in
`KPR_DATA_DIR` is **not** rebuilt now, so that quant's QR1 run keeps a fixed input. The next
panel rebuild (end of DR1) includes the floor. Quant should then rerun `events`.
