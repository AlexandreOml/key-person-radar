# Status: quant
Updated: 2026-11-29
Current: shock counts for relaxed thresholds on the real panel (branch quant/threshold-scan), PR open, for the user to decide; first real run of Q4, Q5, Q7 (PR #50) also open
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), all merged; real events table written to processed/events (26 shocks, 15 usable, test split empty); filter funnel and event study in processed/validation
Blocked: H1 (negative vs positive) and the test split: the panel has no tone and no article in 2024-2025; thresholds await the user's choice (decisions/quant/2026-11-29-threshold-scan.md)
Needs from others: user: thresholds; data: news and tone for 2024-2025 (and tone before), MCD/CMG/UNH prices and pageviews, Mark Schneider in persons.yaml, answer on the flat-window z (+inf, 7 of 26 shocks); main: a nullable z_news in the events contract if shocks without news are adopted
Next: re-run Q4, Q5, Q7 (and the FF3 robustness) as soon as quant.yaml or the panel changes; docs/final/02 in week 4
