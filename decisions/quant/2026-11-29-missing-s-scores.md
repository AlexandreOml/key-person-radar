Date: 2026-11-29
Session: quant
Decision: Q10-Q12 skip missing S- / S+ (contract #60) and never draw a conclusion from them; V is tested as before
- Context: with the attention-only sample every event is neutral until a tone source lands (QR2 / QR3), so ml publishes V but leaves S- and S+ missing (PR #60, decisions/ml/2026-11-29-s-minus-s-plus-reporting.md). Prepared on the fixtures before the real scores (QR4).
- Q10 (natural experiments): already safe. The ex ante score of a missing S is missing, and the Spearman and the comparison with the naive score are computed on non-missing pairs only, so the summary row of S reads n = 0 with no correlation. A test guards it.
- Q11 (H2-H5): means per person skip missing years. H2 keeps persons with both S- and S+. H3 counts non-missing persons per group. H4 builds year pairs and the succession jump from scored years only. The jump used to be counted with a missing value, so a succession appeared with no jump to measure. H5 now says "not estimable (score or interval missing)" with overlap = None. Before, a comparison with a missing bound came out as "intervals overlap: no conclusion", which reads like a finding.
- Q12 (Nvidia case): expected_abs_car is None when the S of the shock's sign is missing, and the verdict says "not computable: S- / S+ not estimable yet". Before, a missing S gave a ratio of NaN that fell through to "consistent". The report prints "not estimable yet" for missing scores.
- On real data these tables will show S rows with n = 0 until signs exist; docs/final and the app must present them as not estimable, not as null results.
Why: request of 2026-11-29 relayed by the planning session (prepare Q10-Q12 for contract #60 on the fixtures); PARALLEL_SESSIONS.md §12 (QR4).
