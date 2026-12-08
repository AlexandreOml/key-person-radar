Date: 2026-12-08
Session: data
Decision: Kering (KER) earnings dates 2014-2025 from free official copies of Kering's own
press releases (follow-up of decisions/data/2026-11-28-earnings-eu.md, where KER was left to
the team)
- Main source: the AMF regulated-information archive (info-financiere.fr, open data published
  by the DILA, no key needed). Its feed lists every regulated release of ISIN FR0000121485
  with a PDF. The date kept is the one **printed at the top of page 1** of the release
  ("21.02.2014", "8 février 2024"), read with poppler's pdftotext, never the filing time:
  a filing can come late (Q3 2019: release dated 24.10.2019, filed 2019-10-25 11:55).
  40 releases come from these PDFs. For the four 2021 releases the archive has no PDF; their
  AMF record (title "Kering: 2020 Annual Results" etc. and dissemination time) is the source.
- Gaps in the AMF archive (no filing at all): FY 2016, FY 2017, H1 2018, Q3 2018, plus
  H1 2017 (only the half-year report was filed) and Q1 2020. They come from Kering's own
  documents on kering.com as archived by the Wayback Machine: the press-release PDFs (date on
  page 1), the H1 2018 results presentation ("2018 First-Half results, July 26, 2018") and
  the news page of the Q1 2020 release ("mardi 21 avril 2020").
- Rejected candidate: the AMF filing of 2018-02-13 06:35 is the Puma share distribution
  release, not the FY 2017 results (those come from the archived kering.com PDF, same day).
- 2024-03-19 (preliminary Q1 2024 revenue, filed by Kering as "communiqué sur comptes,
  résultats") is kept as a results-like release, like the preliminary Stellantis figures of
  2025-07-21. The Covid-19 impact note of early 2020 is not: it was not filed as results.
- The dates are listed in scripts/data_earnings_eu.py (`KERING_RELEASES`), each with its
  source URL, like the FCA list; rows carry `source: company_calendar`, `checked_by:
  claude-data` and the URL in `note`. The parsing step is not in the repository: pypdf is not
  installed in the data environment, and the dates were read once and checked by hand.
Result: 49 KER releases (FY, Q1, H1, Q3 every year 2014-2025, plus 2024-03-19). `earnings`
2,467 dates for 60 companies (2,418 for 59 before). In the panel only the earnings_window of
Francois-Henri Pinault changes (144 sessions now flagged; nothing else differs).
Why: dossier §5.6, §6.4, §7.4 (earnings days filtered out of the shock sample).
Alternatives considered: kering.com pages (rejected: JavaScript lists, CMS dates); the AMF
filing time for every release (rejected: late filings); third-party calendars such as
yfinance or MarketScreener (rejected: not the company's own statement, and yfinance has none
for KER); leaving KER to the team (rejected: a free official source exists).
