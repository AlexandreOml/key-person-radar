Date: 2026-11-29
Session: quant
Decision: Q10 and Q11 run on ml's first real scores (V only); Q12 cannot run yet; the validation of V is reported apart from the departures that calibrate lambda
- Inputs: processed/scores/scores.parquet (#67), 391 person-years 2015-2023, 62 persons, 41 companies; S- and S+ are empty (no signed event, contract #60), V is present. No score for 2024-2025, so the test split is not touched; the score-based tables read no test-period CAR except the reserved natural experiments of 2024 (below).
- Q10 change, asked by ml (coordination/inbox/quant/2026-11-28-ml-lambda-calibration-departures.md): `validate_scores` flags `used_for_calibration` with ml's rule (unwanted departure dated up to the end of the training split) and reports two samples, "clean" (the validation proper) and "all".
- Q10 result (|CAR[0,2]| of the natural experiments vs the ex ante score of the previous year; 25 candidates with a CAR, 12 with a score; MCD, CMG and UNH have no price in the study tables and no score):

| sample | score | n | Spearman | 95 % CI | vs naive views |
|---|---|---|---|---|---|
| clean | V | 8 | +0.14 | [-0.65, 1.00] | -0.31 [-1.49, 1.19] |
| clean | naive views | 19 | +0.10 | [-0.38, 0.57] | |
| all | V | 12 | -0.01 | [-0.67, 0.72] | -0.17 [-1.03, 0.68] |

  No evidence either way: 8 clean cases cannot separate V from zero or from the naive score. 4 of the 12 scored cases (Marchionne, Musk 2018, Ghosn, Dimon 2020) are calibration departures. 3 clean cases are dated 2024 (Calhoun, Tavares, Gelsinger): reserved natural experiments, outside the test split by design (§11.2), scored with end-2023 V. Brian Niccol's naive views read 0 (page id to check on the data side).
- Q11 result (python -m kpr.validation.hypotheses, processed/validation/hypotheses_*.csv):
  - H2 (asymmetry S-/S+): not estimable, n = 0.
  - H3 on V: founders 8.43 % vs others 6.16 % (19 vs 43 persons, one-sided Mann-Whitney p < 0.001); media 7.18 % vs control 4.31 % (55 vs 7, p < 0.001).
  - H4 on V: year-on-year Spearman 0.96 over 328 pairs; 15 CEO successions, mean jump 1.05 pt vs 0.52 pt for ordinary changes (p = 0.002).
  - H5 (Huang vs Pouyanne): not run. Patrick Pouyanne is not in the panel: data's views filter (>= 200 median daily views during the mandate, decisions/data/2026-11-29-panel-real.md) keeps 68 of 135 persons and drops him, like 58 others (most European CEOs). The dossier pair needs either an exemption for the H5 persons or another pair; that is the user's call.
- Caveat that changes the reading of H3 and H4: V tracks the stock's volatility. Spearman of V with the company's annualised return volatility of the same year: 0.71 over 391 person-years. In a rank regression per person of V on founder, media and volatility rank (62 persons, ad hoc), volatility carries it (coefficient 0.92, t = 11.9), and founder (t = -0.5) and media (t = -0.2) vanish. So the H3 gaps and much of the H4 stability are those of volatile companies (tech founders, persistent volatility), not yet a person effect. Sent to ml (coordination/inbox/ml/2026-11-29-quant-v-tracks-volatility.md). Q11 should report a volatility-controlled H3 once ml has decided how V treats volatility.
- Q12 (Nvidia 2026): not run. It needs the 2025-2026 pageviews and prices (passed with --views, --prices, --market; not collected) and Jensen Huang's end-2025 score (scores stop at 2023, as 2024-2025 is the test period); S- / S+ are missing anyway, so the verdict would read "not computable" (#65).
Why: PARALLEL_SESSIONS.md §12 (QR4), dossier §11.2, §11.5, §11.6; request of 2026-11-29 relayed by the planning session.
