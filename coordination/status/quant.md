# Status: quant
Updated: 2026-11-28
Current: weekend shocks keep their real UTC day, company-page z = panel definition (branch quant/weekend-utc), PR open
Done: Q1-Q13 and the company id alignment, all merged (#3-#37); review comments on data PRs #33-#35
Blocked: Q4/Q5/Q7 real run waits for the real panel in KPR_DATA_DIR (data: D8 gdelt_daily via FNSPID, then D11); Fama-French variant of Q9 waits for the ff_factors collector (data, D14)
Needs from others: data: real panel, ff_factors table, MCD/CMG/UNH prices and pageviews, Mark Schneider in persons.yaml, answer on the flat-window z (+inf, PR #34 comment)
Next: real run of Q4, Q5 (events table) and Q7 as soon as the panel exists, with the filter counts for docs/final/02; then the FF3 robustness variant once D14 is merged
