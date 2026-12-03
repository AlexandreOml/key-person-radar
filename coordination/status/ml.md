# Status: ml
Updated: 2026-12-03
Current: "V + volatility benchmark" (branch ml/mr3-scar, PR #77): MR1 V kept and reproduced
  exactly, benchmark and gap exported, app presents V as a stock-level estimate, no ranking
Done: M1-M11, M13, MR1 (#57, #64, #67), MR2 (#68), app texts (#70), high-V check (#71) merged
Blocked: S-/S+ need tone (0 tone_rel; 18 FinBERT-signed events in train + validation)
Needs from others: quant, QR4 can use scores.parquet (unchanged MR1 V) and
  processed/scores/value_benchmark.parquet for a volatility-controlled H3
Next: wait for the review of #77; MR3 after a tone source. M12 only with the user's written go
