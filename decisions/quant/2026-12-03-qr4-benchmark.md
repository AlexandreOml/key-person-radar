Date: 2026-12-03
Session: quant
Decision: H3 and H4 are run on V, on ml's volatility-only benchmark and on the gap, for both lambda choices; no person effect beyond volatility shows on the gap
- Inputs: processed/scores/value_benchmark.parquet (#77), 391 person-years 2015-2023, train and validation only; `kpr.validation.benchmark_tests` refuses any year of the test split. Definition and lambda choice: decisions/ml/2026-12-02-v-and-volatility-benchmark.md. No person is ranked: outputs are group comparisons (processed/validation/benchmark_*.csv).
- Both lambdas, as asked: ml kept V's lambda (3.018) for the benchmark after seeing that its own lambda (4.89 with sigma, 4.32 with sigma and size) put the benchmark above V almost everywhere. V and the benchmark are linear in lambda, so the own-lambda version is bench x lambda_own / 3.018 (point values only; ml's paired intervals exist for the kept version). Rescaling leaves the benchmark's ranks unchanged, so only the own-lambda gaps differ.
- Check: the quant recomputation gives ml's figures (kept gap: median -0.04, 13 intervals above zero and 73 below, Spearman with volatility -0.23; own lambda: median -3.88, 1 % above zero).

| gap | median | share > 0 | CI > 0 / < 0 | rho with volatility |
|---|---|---|---|---|
| V - bench (kept lambda) | -0.04 | 48 % | 13 / 73 | -0.23 |
| V - bench with size (kept) | -0.10 | 45 % | 7 / 58 | -0.27 |
| V - bench (own lambda 4.89) | -3.88 | 1 % | n/a | -0.58 |
| V - bench with size (own 4.32) | -2.65 | 2 % | n/a | -0.56 |

- H3, founders vs others (19 / 43 persons) and media vs control (55 / 7), one-sided Mann-Whitney "first group higher":
  - V: 8.43 vs 6.16 (p < 0.001); 7.18 vs 4.31 (p < 0.001). The benchmark shows the same gaps (10.03 vs 6.45; 7.97 vs 4.23, both p < 0.001).
  - Gap, kept lambda: founders -1.60 vs others -0.29 (p = 0.995), media -0.79 vs control +0.07 (p = 0.87); with size, p = 0.997 and 0.86. With the own lambda, p = 1.00 and 0.998. In no variant are founders or media higher on the gap.
  - Rank regression per person (62) of each score on founder and media, then with the stock's volatility rank: on V, founder t = 3.1 and media t = 3.3 without control, -0.5 and -0.2 with it (volatility t = 11.9). On the kept gap, founder t = -2.5 (p = 0.015) without control and -1.3 (p = 0.22) with it; media is never significant. The own-lambda gaps give the same picture (founder t = -4.1 without control, -1.7 with it).
  - Reading: the founder and media gaps of V are those of the benchmark, so they are volatility. Where V departs from the benchmark, founders sit lower, and that difference itself mostly goes with volatility.
- H4 (328 year pairs, 15 CEO successions): year-on-year Spearman V 0.96, benchmark 0.97, gap 0.83 (kept) / 0.91 (own). Succession jumps exceed ordinary changes for V (p = 0.002), for the benchmark (p = 0.005) and for the gap (p = 0.001 in every variant). Not read as a person effect: the benchmark, which knows nothing of the person, jumps too, so successions come with volatility changes; and V's profile uses the whole features table, so person-level features that change with the CEO can move the gap mechanically. 15 jumps against 328 ordinary changes, nominal p-values.
- Conclusion for docs/final and the app: on these scores, V is a stock-level estimate. H3 is not supported once volatility is accounted for, in either lambda variant. H4 stability is mostly the stability of volatility. H2 and H5 wait for signed events and the panel with Patrick Pouyanne (QR3).
- Code: `hypotheses.h3_groups` and `h4_stability` take a `columns` argument (default unchanged); `hypotheses.founder_media` is shared; new `kpr.validation.benchmark_tests`.
Why: user decision of 2026-12-02 ("V + repère volatilité"); request of 2026-12-03 relayed by the planning session (treat both lambda variants, train and validation only, no ranking, V alone not read as a person effect); dossier §10.7, §11.5.
