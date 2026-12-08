Date: 2026-12-08
Session: data
Decision: GDELT tone through BigQuery: one-year feasibility test (2022), then no further
query; the study stays on the version without tone (tag v0.4-fallback-sans-ton)
- User decisions of 2026-12-08: first no full pass (asked in the data session, 21:40), then
  "lance le minimum pour voir si ça fonctionne (que 1 année par exemple)" (relayed by the
  planning session, which ran the query from the data worktree), then "non ne lance pas les
  autres années, on conserve nos crédits". No other year is queried this month.
- The 2022 query (project kpr-gdelt, 2026-12-08 23:44): dry run 23.66 GB, cap
  (maximum_bytes_billed) 23.88 GB, processed 23,658,383,644 bytes, billed 23,659,020,288
  bytes = 23.66 GB, i.e. 2.3 % of the 1 TiB monthly free quota (dry runs are free). Result:
  18,674 person-days, 119 persons, 2022-01-01 .. 2022-12-31, cached in
  raw/gdelt/2022.parquet (not used by any study table).
- Content (planning session's check): median 4 articles per person-day, tone_mean present
  on every row, tone_std on 73 %. Against quant's processed/events: of 161 kept shocks in
  2022, 138 have GDELT articles that day and 120 have at least 3 (the minimum for tone,
  dossier §6.4); 43 of their 46 persons are found.
- What the panel would gain (scratch build in memory, 47 selected persons in office in 2022,
  11,082 person-sessions; nothing written to gdelt_daily or the panel):
  | 2022 | panel today | with GDELT, from 2022-04-01 | with GDELT, whole year |
  | --- | --- | --- | --- |
  | tone_rel | 0 % | 54.8 % | 52.7 % |
  | z_news | 16.2 % | 93.9 % | 84.8 % |
  The whole-year figures are lower only because the z-score (65 days) and tone (90 days)
  reference windows lack history when 2022 is the only cached year. 41 of the 47 persons
  get a tone on at least one day; 213 person-days of 2022 meet the news-confirmed rule of
  §7.2 (z_wiki > 3, z_news > 2, >= 3 articles), against 37 over the whole 2014-2025 panel
  today (3 of them in 2022).
- Bug found and fixed on the way (#105): the cached file stored dates as BigQuery's
  `dbdate` type, unreadable in a fresh process without db_dtypes; it was rewritten once from
  itself (identical content, no new query).
- Feasibility result for the report: the pipeline works end to end on BigQuery (exact dry
  runs, per-year byte caps, cache), and one year shows that GDELT would give a tone to about
  three quarters of the kept shocks (120 of 161 in 2022) and to about half of all
  person-sessions.
- Future work: the 10 other years cost about 383.7 GB (407.40 GB in total minus 2022), i.e.
  about 35 % of a monthly free quota: one pass in a later month (`python -m kpr.collect.gdelt
  --year 2015 ... 2025` skips the cached 2022), then `--build`, clean, panel, and QR3 (news-
  confirmed sample and signed events, S- and S+, H2).
Why: dossier §5.3 (economy rules, D5), §6.4, §7.2, §12 (honest reporting).
