Date: 2026-12-02
Session: ml
Decision (user, 2026-12-02, "V + repère volatilité", option c of 2026-12-02-mr3-scar.md): keep the
MR1 V, publish it next to a volatility-only benchmark with the gap between the two, present V as a
stock-level estimate, and stop ranking persons.
1. V is the MR1 V, reproduced exactly. Model: the |CAR| Lasso of MR1 (alpha 0.001), pinned in
   ml.yaml `value` so that V no longer depends on whichever model was trained last; inputs without
   sigma_est and finbert_net (absent in MR1); events: the MR1 snapshot
   processed/scores/events_mr1.parquet (copied from the app export of #67, it carries the MR1
   car_pred). `python -m kpr.scores.value --events processed/scores/events_mr1.parquet` gives
   value.parquet equal to scores.parquet: max difference 2e-15 on v_pct, 7e-15 on v_hi; lambda
   3.018 on the same 2 departures (Ghosn 2018, Dimon 2020). scores.parquet and the app's scores,
   events, daily and entities files are unchanged since 2026-11-29.
2. Benchmark (kpr.scores.benchmark): the |CAR| model is replaced by E|CAR| = exp(a + b log sigma),
   sigma = market-model residual sd on [J-250, J-30] (vol_20d if missing), quasi-Poisson fit on the
   training split only; same profiles, same lambda draw by draw, same bootstrap resamples (paired
   gap). A second version adds the log market cap (bench_size / gap_size). File:
   processed/scores/value_benchmark.parquet, exported to app/data/benchmark.parquet. No contract
   change: the `scores` table is untouched.
   Why V's lambda and not a lambda of its own: lambda rests on 2 departures. With its own lambda
   (4.89), the benchmark sat above V for 99 % of the rows, only because sigma_est missed the March
   2020 turmoil before Dimon's event (sigma_est 0.8 % against vol_20d 2.5 %). This choice was made
   after seeing the variants, so all of them are recorded (median gap, share of gaps above 0,
   Spearman of the gap with volatility):
   | benchmark input | lambda | median gap | gap > 0 | rho(gap, vol) |
   | --- | --- | --- | --- | --- |
   | sigma | own 4.89 | -3.88 | 1 % | -0.58 |
   | sigma | V's 3.02 (kept) | -0.04 | 48 % | -0.22 |
   | sigma + size | own 4.32 | -2.65 | 2 % | -0.56 |
   | sigma + size | V's 3.02 (kept) | -0.10 | 45 % | -0.27 |
   | vol_20d | own 3.29 | -0.95 | 17 % | -0.14 |
   | vol_20d | V's 3.02 | -0.36 | 32 % | -0.03 |
3. Results (391 person-years, train + validation; nothing on test): Spearman with same-year
   volatility: V 0.711, benchmark 0.757, gap -0.225; V against benchmark 0.805 (0.90 with size).
   The 90 % interval of the gap lies above zero for 13 rows and below zero for 73 (about 20 each
   way expected by chance); latest year per person: 0 above, 23 below, out of 62. V carries no
   detectable information beyond volatility; where it differs, it is lower.
4. App: V is called a "stock-level estimate" on every page that shows it, with the benchmark and
   the gap next to it, and the sentence "V mostly follows the stock's volatility (Spearman 0.711)
   ... calibrated on 2 abrupt departures". No "X % of a company's value at risk" for a person, no
   top 10, no ranking: the Leaderboard becomes "All estimates" in alphabetical order; the Compare
   page shows S- / S+ bars only when they exist. export_app refuses a benchmark computed next to
   another V than the one in `scores` (guard against mixing runs), and takes --events for the
   snapshot.
Also recorded (details in 2026-12-02-mr3-scar.md): the standardised-CAR version of V failed its
criterion (Spearman with volatility 0.711 -> 0.745, V up to 85.6 %) and stays a diagnostic
(value_scar_mr3.parquet); ceo_age is not stable on the QR2 events; while preparing #71 I printed
|CAR| summaries over 16 test events (8 per person), used by no model or setting.
Why: user decision above; dossier §10.7 (a V that only mirrors the stock is a warning sign) and
§12.4 (honest display).
