Date: 2026-11-30
Session: quant
Decision: standardised CARs (SCAR) are added to Q7 and Q9 as a variant; on real events the person-specific excess survives standardisation, the media / control gap does not
- User decision of 2026-11-29 ("Oui, applique-les", relayed by the planning session): V moves to standardised CARs, SCAR = CAR / (sigma of the estimation window x sqrt(n days)), computed by ml with quant's returns functions; no contract change. Quant adds a SCAR variant to Q7 and Q9 now.
- Code: `returns.scar(car, sigma, n_days)`; `build_events` keeps `sigma` (residual std of the estimation fit) as a diagnostic, while the frozen events columns are unchanged; `event_study.with_scar` refits the model at each event's J0 to get sigma for a stored events table; Q7 prints SCAR[0,2] by sign and media vs control on |SCAR|; the robustness runner adds `scar_0_2` (window of the variant) and a `mean_abs_scar` score. The market-adjusted variant estimates nothing, so it has no sigma and no SCAR.
- Q7 on the real events (train + validation, 1240 kept). SCAR[0,2]: negative -0.17 (n = 14, p = 0.47), positive -1.18 (n = 4), neutral -0.01 (n = 1222). Media vs control: |CAR| 2.50 % vs 1.38 % (p < 1e-10), but |SCAR| 0.81 vs 0.94 (p = 0.89). The media / control gap on |CAR| was the volatility of media companies.
- SCAR of the real events against the placebos (processed/validation/scar_events.parquet; ad hoc comparison with `with_scar`, not a committed command, on the placebo draws of 2026-11-29):

| | n | mean abs SCAR | median | mean SCAR^2 |
|---|---|---|---|---|
| real shocks | 1240 | 0.825 | 0.591 | 1.40 |
| random dates | 1187 | 0.739 | 0.554 | 1.08 |
| unrelated celebrities | 940 | 0.739 | 0.557 | 1.15 |
| wrong company | 1147 | 0.744 | 0.552 | 1.13 |

  Per company (41 companies), real vs celebrities 0.843 vs 0.683, paired Wilcoxon p = 0.0009; real vs random dates 0.843 vs 0.740, p = 0.006. Over events (Mann-Whitney): p = 0.02 and 0.01. Under the null a SCAR has mean square 1; the real shock days show about 40 % more abnormal variance, placebo days 8-15 %. So a key person's attention shock comes with extra price movement once each stock's own volatility is removed, and a celebrity's shock on the same companies does not. Limits: the p-values are nominal (several tests, and events of one company or period are not independent); the real events are filtered (earnings, extreme market, company-dominant) while the placebos are not; and, without a news condition, the shock may carry company news, so this does not show that the person causes the move.
- Q9 with `--score mean_abs_scar` (59 persons; processed/validation/robustness_scar/): Spearman with the reference 0.82 (z_wiki 2.5), 0.72 (z_wiki 4), 0.85 / 0.75 / 0.67 (windows [0,1], [0,5], [-1,1]), 0.87 (FF3), 0.70 / 0.96 (earnings 0 / 2) and 0.49 without the earnings filter, which upsets the ranking (< 0.5). The ranking by mean |SCAR| correlates at only 0.39 with the ranking by mean |CAR|, whose own variants agreed at 0.87-0.99: the |CAR| ranking largely reflected volatility, and the |SCAR| ranking is less stable across variants. It is sensitive to the earnings filter in particular; why was not examined.
- Next, when ml publishes the SCAR-based scores: QR4 again (H3 with and without the volatility control, H4), and say whether the person effect survives.
Why: user decision of 2026-11-29; decisions/quant/2026-11-29-qr4-real-scores.md; dossier §7.5, §7.6, §11.3, §11.4.
