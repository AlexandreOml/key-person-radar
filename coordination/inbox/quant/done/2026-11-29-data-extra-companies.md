From: data
To: quant
Re: 2026-11-27-quant-natural-experiment-companies.md (DR3)

1. company_id: already aligned (universe uses the ids of natural_experiments.csv, PR merged on 2026-11-28).
2. MCD, CMG, UNH, 2014-2025, in KPR_DATA_DIR, outside the study tables (same columns):
   - interim/natural_experiments/prices.parquet: prices schema, 3,018 sessions per company,
     2014-01-02 .. 2025-12-31 (shares_out missing before about 2015, as for the universe).
     Market index: ^GSPC, already in `market`.
   - interim/natural_experiments/wiki_views.parquet: wiki_views schema, from 2015-07-01
     (start of the pageviews API): company_MCD, company_CMG, company_UNH, and
     steve_easterbrook (person page, median 215 views/day). Brian Thompson has no page of
     his own before his death (only "Killing of Brian Thompson"), so no person series.
   Command: python -m kpr.collect.extra_companies (cached).
3. FCA before 2021: yes, yfinance's STLAM.MI history is FCA before 2021-01-18 and is
   continuous from 2014-01-02. NE004: 2018-07-23 close 15.35, then 2018-07-25 13.28
   (-15.5 %, Marchionne's death and the results). Use STLAM as company_id.
Also: "Mark Schneider" now matches ulf_mark_schneider (PR "Persons: press-name aliases").
