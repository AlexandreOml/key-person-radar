# Status: ml
Updated: 2026-11-29
Current: MR1 preparation (branch ml/mr1-missing-news): every ml step accepts a missing z_news
  and a missing tone; rule for reporting S-/S+ recorded; PR open, tests on fixtures
Done: M1-M11 and M13 merged (PRs #2, #5, #7, #9, #10, #11, #32, #36, #38, #39, #40, #41)
Blocked: the MR1 real run waits for QR1 (attention-only events) and contract #53 (nullable
  z_news); S-/S+ need signed events (0 of 1,568 today): FinBERT (DR2 -> MR2 -> QR2) or GDELT (DR1)
Needs from others: user, contract decision on nullable S-/S+ in `scores`
  (inbox/user/2026-11-29-contract-nullable-s-scores.md); data, DR2 headlines for MR2
Next: MR1 real run (M7, M8, M9, M11, then M10 and M13) once QR1 is merged; MR2 after DR2.
  M12 only with the user's written go
