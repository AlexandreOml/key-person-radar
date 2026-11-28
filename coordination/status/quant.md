# Status: quant
Updated: 2026-11-29
Current: Fama-French 3 variant of the robustness runner from the ff_factors table, on fixtures (branch quant/ff3-variant), PR open; weekend shocks / shared z-score (PR #45) also open
Done: Q1-Q13 and the company id alignment, all merged (#3-#37); review comments on data PRs #33-#35
Blocked: Q4/Q5/Q7 real run waits for the real panel in KPR_DATA_DIR (data: D8 gdelt_daily via FNSPID, then D11)
Needs from others: data: real panel, MCD/CMG/UNH prices and pageviews, Mark Schneider in persons.yaml, answer on the flat-window z (+inf, PR #34 comment)
Next: real run of Q4, Q5 (events table) and Q7 as soon as the panel exists, with the filter counts for docs/final/02; the FF3 variant runs on real data once D14 (PR #46) is merged, no code change
