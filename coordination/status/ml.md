# Status: ml
Updated: 2026-12-02
Current: MR3 with standardised CARs (branch ml/mr3-scar, draft PR): run done up to V, criterion NOT met
  (V-volatility Spearman 0.711 -> 0.745, V up to 85.6 %), scores and app NOT republished
Done: M1-M11, M13, MR1 (#57, #64, #67), MR2 (#68), app texts (#70), high-V check (#71) merged
Blocked: the user must choose how V is published (decisions/ml/2026-12-02-mr3-scar.md);
  S-/S+ need tone (0 tone_rel; 18 FinBERT-signed events in train + validation)
Needs from others: quant, do not re-run QR4 yet: scores.parquet is still MR1; nobody should run
  export_app until the decision (value.parquet is the SCAR run)
Next: apply the user's choice, then smoothing and export_app. M12 only with the user's written go
