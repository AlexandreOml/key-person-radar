# Status: quant
Updated: 2026-11-29
Current: Q8 placebos and Q9 robustness (with FF3) run on the current real events, results recorded (branch quant/real-placebo-robustness), PR open; small sample, read as a plumbing check
Done: Q1-Q13, company id alignment, weekend UTC shocks (#45), FF3 variant (#47), real run of Q4, Q5, Q7 with the filter funnel (#50), relaxed-threshold counts (#51), all merged; real events, placebo and robustness outputs in processed/events and processed/validation
Blocked: H1 (negative vs positive), person-level robustness and the test split: the panel has no tone and no article in 2024-2025; thresholds await the user's choice (GDELT 2017-2025 collection or shocks without news, decisions/quant/2026-11-29-threshold-scan.md)
Needs from others: user: that choice; data: news and tone for 2024-2025 (and tone before), a panel of unrelated celebrities for the unrelated_people placebo, MCD/CMG/UNH prices and pageviews, Mark Schneider in persons.yaml, answer on the flat-window z (+inf, 7 of 26 shocks); main: a nullable z_news in the events contract if shocks without news are adopted
Next: re-run Q4, Q5, Q7, Q8, Q9 as soon as quant.yaml or the panel changes; docs/final/02 in week 4
