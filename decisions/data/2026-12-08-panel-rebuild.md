Date: 2026-12-08
Session: data
Decision: rebuild the panel before DR1 ends, with the views-filter exemption (#74) and with
pageviews that stay missing before a Wikipedia page exists
- Bug: `kpr.collect.wiki.build_table` set views_total to 0 on days where the English page
  had no data and the person had no local-language page. The 0 placeholder of
  `views_local` ("no local page") was read as data. A page created late therefore read 0
  instead of missing before its creation, against dossier §6.4 ("never zero").
- Brian Niccol: his English page was created on 2024-08-13 (creation log), the day of the
  Starbucks / Chipotle announcement (NE017, NE018). The French page dates from 2024-08-23 and
  the Arabic and Malay pages from later. No page existed before, in any language, and no
  redirect: the page id is right, the series is empty. His views over the year before the
  event are now **missing**, not 0, so quant's naive score for NE017 and NE018 is missing.
  Treating "no page" as 0 views is a modelling choice that belongs to quant
  (decisions/quant/), not to the data table.
- Fix: a day has data only if a page that exists returned views for it. 59,383 page-days
  move from 0 to missing (55 pages, all persons whose page was created during the study or
  never). Christophe Fouquet (nl page created 2026), Olivier Blum (fr page 2026) and Clotilde
  Delbos (en page 2021, after her 2019-2020 mandate) now have no views at all during their
  mandates; they were dropped before (median 0) and are still dropped.
- Side effect on the §4.4 views filter: medians are now taken over the days with data.
  Brian Armstrong (Coinbase, English page created during his mandate) goes from 41 to 256
  median views and **enters the panel**. Seven other medians change but stay under 200
  (Alfred Kelly, Bob Swan, Craig Menear, Joaquin Duato, Larry Fink, Ryan McInerney,
  Ted Decker). Vlad Tenev goes from 210 to 329 (already selected).
- Patrick Pouyanne is selected through the exemption of #74 (median 191 views/day). His
  panel starts on 2014-10-22 (start of his mandate as CEO of TotalEnergies).
- Not changed: gdelt_daily (DR1 still running, tone source not chosen). Since #55 the
  configured news source break is 2017-01-01, so z_news is missing from 2017-01-01 to
  2017-03-06 although FNSPID titles exist then. This is what the DR1 panel will need; the
  first real panel (break 2024-01-01) kept those 65 days.
Result (2026-12-08 19:02): processed/panel/panel.parquet, 133,806 rows, 70 persons,
44 companies, 2014-01-02 .. 2025-12-31. Coverage: views 87.1 %, z_wiki 86.1 %, ret 90.2 %,
z_news 18.1 %, tone_rel 0 %. z_wiki > 3 on 5,421 person-days (5,267 before). Days with
views exactly 0: 1 (770 before). Pouyanne 2,865 rows (views 94 %, z_wiki 93 %, 101 days with
z_wiki > 3); Niccol 330 rows (z_wiki 98 %: his first sessions lack 30 days of history).
Cleaning: 14 robot spikes set to missing, as before.
Why: dossier §4.4, §6.4, §6.6, §11.2 (naive score), §11.5 (H5).
Alternatives considered: waiting for DR1 (rejected by the user: H5 needs Pouyanne now);
giving Niccol 0 views before his page existed (rejected: §6.4, and it would hide that the
naive score has no data); excluding persons whose page appears during the mandate (rejected:
not in the dossier, and the views after creation are real).
