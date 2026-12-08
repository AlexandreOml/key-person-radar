Date: 2026-12-08
Session: data
Decision: GDELT GKG through BigQuery, 2015-02-19 .. 2025-12-31 (user plan of 2026-12-08,
relayed by the planning session), one pass only this month
- Project `kpr-gdelt` (sandbox, no billing), application-default credentials of the user.
- Dry run of every yearly query, exact and free (`python -m kpr.collect.gdelt
  --dry-run-years`, run 2026-12-08 21:09), instead of one month extrapolated:

  | year | bytes (GB, 10^9) |
  | --- | --- |
  | 2015 (from 02-19) | 42.18 |
  | 2016 | 60.64 |
  | 2017 | 51.83 |
  | 2018 | 44.89 |
  | 2019 | 37.08 |
  | 2020 | 29.47 |
  | 2021 | 26.93 |
  | 2022 | 23.66 |
  | 2023 | 31.51 |
  | 2024 | 31.68 |
  | 2025 | 27.55 |
  | total | **407.40** (= 379.4 GiB, the 379 "GB" of the console, which counts in GiB) |

  That is 37.1 % of the 1 TiB monthly free quota: under the 50 % of rule D5, so GDELT, and
  under the 500 GB stop line set by the planning session.
- Real queries, one per year, in order: each carries `maximum_bytes_billed` = that year's
  dry-run bytes + 0.5 % + 100 MB (BigQuery bills whole MB), so a query that would read more
  than announced is refused instead of billed. Each year is written to raw/gdelt/<year>.parquet
  before the next starts; a cached year is never queried again (tested).
- Query changes before the pass, free (the bytes depend only on the four columns and the
  partitions, checked: 2015 still 42.18 GB): `SAFE_DIVIDE` for the share of negative tone
  (a person-day without a readable tone made the whole yearly query fail on a division by
  zero) and `COUNT(DISTINCT url)` for n_articles. 276 aliases for 135 persons.
- Not included: the 25 unrelated celebrities of the placebo (adding aliases costs no bytes,
  but nobody asked and their aliases would have to be written by hand).
- DR1 (GDELT DOC API) stopped: no DR1 process and no scheduled retry on this machine, and its
  cache has not changed since 2026-11-29 00:49.
- Outcome: the full pass was not run. Only 2022 was queried, as a feasibility test, and the
  user then kept the remaining credits (decisions/data/2026-12-08-gdelt-2022-feasibility.md).
Why: dossier §5.3 (the five economy rules), §6.4, task D5.
