Date: 2026-11-29
Session: quant
Decision: first real run of Q4, Q5 and Q7 with the default thresholds; the events table is written as is and its limits are stated
- Inputs: data's real panel (processed/panel/panel.parquet, 127 923 rows, 2014-2025) and the interim tables of 2026-11-29, code of origin/main after #45 and #47 (date_utc is the real UTC day). Command: `python -m kpr.build.events`, then `python -m kpr.validation.event_study`, then `python -m kpr.validation.final_numbers --out processed/validation/quant_numbers_default.json` (event study printout in processed/validation/event_study_default.txt). docs/final is left untouched until week 4.
- Funnel with the default thresholds (z_wiki > 3, z_news > 2, n_articles >= 3, clusters of 10 days): 37 peak person-days, 26 shocks after clustering. Each shock is counted at its first failed filter: earnings 9 removed (flagged 9), company_dominant 0 removed (flagged 1, an event already out for earnings), extreme_market 0, short_history 2 (Square before its 2015 listing, Palantir in 2016 before its 2020 listing), missing_returns 0, split_gap 0. Usable: 15 (train 12, validation 3, test 0, reserved 0). Largest filter: earnings.
- Event study on train + validation (test not read): CAR[0,2] mean +0.21 %, t = 0.47, p = 0.65 (n = 15); CAR[-5,-1] mean -0.61 %, p = 0.50; media 13 vs control 2, |CAR| p_welch 0.76.
- Limits the run makes visible, all on the data side, none changed here:
  1. No tone in the panel (tone_rel empty: news before 2024 comes only from FNSPID titles), so every event is neutral and the negative / positive comparison (H1) cannot be run.
  2. No articles in 2024-2025 (n_articles = 0 on every row), so the test split holds no shock at all; M12 would have nothing to score.
  3. All 15 usable events are US companies (FNSPID covers US tickers only).
  4. 12 of the 26 shocks are Warren Buffett / BRK (annual meeting and letter, often in an earnings window); 7 of 26 have z_news = +inf (no article in the baseline window, so three articles are enough), the flat-window case raised on #34.
  5. 17 z_wiki values are +inf for the same reason; none of them has news, so none becomes a shock with these thresholds.
- Relaxed thresholds that the user may choose are counted, without changing the defaults, in a separate entry of the threshold-scan task.
- Fixed with this run: final_numbers.m12_run_date read any decisions/ml entry mentioning M12 (ml writes "M12 forbidden"), so it reported a test run on 2026-11-28 that never happened; only an entry whose name holds "m12" or "test" now counts.
Why: user request of 2026-11-29 (run Q4, Q5 and Q7 once the real panel exists, keep each filter's count for docs/final/02); dossier §7 and §9.5.
