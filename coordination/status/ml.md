# Status: ml
Updated: 2026-11-29
Current: memory-light features.py (branch ml/features-light, PR #64), output identical, fixtures only
Done: M1-M11 and M13 merged (PRs #2, #5, #7, #9, #10, #11, #32, #36, #38, #39, #40, #41);
  MR1 preparation merged (PR #57: missing z_news and tone accepted everywhere, S-/S+ reporting
  rule in decisions/ml/2026-11-29-s-minus-s-plus-reporting.md)
Blocked: the real MR1 run (QR1 events are ready, contract #53 merged) was stopped for low memory
  and waits for the user's go; S-/S+ need signed events (0 of 1,568 today): FinBERT
  (DR2 -> MR2 -> QR2) or GDELT (DR1)
Needs from others: user, the go for the real MR1 run, and the decision on contract #60
  (nullable S-/S+ in `scores`, request inbox/user/2026-11-29-contract-nullable-s-scores.md)
Next: MR1 real run (features, M7, M8, M9, M11, then M10 and M13) once the user agrees; MR2
  (FinBERT on the 540 real headlines, DR2 merged) without heavy computation for now.
  M12 only with the user's written go
