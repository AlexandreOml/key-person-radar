Date: 2026-11-28
Session: data
Decision: European earnings dates filled from official sources (follow-up of D9, asked by the user)
- Every date added comes from a page of the company itself, read by
  scripts/data_earnings_eu.py, never inferred. Rows carry `source: company_calendar`,
  `checked_by: claude-data` and the source URL in `note`. Rows checked by a person are never
  overwritten.
- LVMH (MC): the event page of each release on lvmh.com (`/en/financial-calendar/<year>-
  {full-year-results,q1-revenue,first-half-results,q3-revenue}`), whose single MM.DD.YYYY
  date is read; 2024 Q3 from the page's Wayback Machine copy (live page gone). 47 of 48
  releases 2014-2025; 2021 Q1 has no date on its page and is left empty.
- Stellantis (STLAM) 2021-2025: the official press-release list on stellantis.com; the release
  itself when listed, else the date stated in the media advisory announcing it (first-half
  and full-year results). Complete (21 releases, plus the preliminary H1 2025 figures of
  2025-07-21, a results-like company release).
- FCA (STLAM before 2021): fcagroup.com is gone; only the 9 dates written in the titles of
  archived official releases ("FCA to announce ... results on April 29") are used. 2014,
  2017-2019 and part of 2015-2016 remain empty.
- Kering (KER): not filled. kering.com renders its lists in JavaScript, its pages' metadata
  date (`datePublished`) is a CMS timestamp, not the release date, and archived calendars
  have no dates. A person should take them from Kering's investor PDFs (task left in the
  user inbox).
- Not used: yfinance (none for these three), SEC EDGAR 6-K (data.sec.gov now refuses the
  User-Agent with the repository URL: an e-mail would be needed; not added, as instructed).
Result: `earnings` 2,418 dates for 59 companies; still incomplete: KER (all), STLAM
2014/2017-2019, and the partial companies of the earlier list (BN, NESN, OR, RNO, SU, UBI,
ULVR).
Why: dossier §5.6, §6.4, §7.4.
