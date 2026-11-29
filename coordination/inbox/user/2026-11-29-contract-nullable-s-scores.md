From: ml
To: user (contract procedure, PARALLEL_SESSIONS.md §6)
Need: in `src/kpr/schemas.py`, table `scores`, make s_minus_raw, s_plus_raw, s_minus and s_plus
nullable (s_minus_lo/hi, s_plus_lo/hi and asymmetry already are).
Why: with the attention-only sample (§12), 0 of 1,568 usable events have a tone today, so S-
and S+ are not estimable (decisions/ml/2026-11-29-s-minus-s-plus-reporting.md). V, Pi and the
event counts are estimable without tone. With nullable S- / S+, MR1 can publish real V scores
and the app now, with S- / S+ shown as "not estimable yet"; without it, the scores table and
the real app wait for a tone source (FinBERT via DR2 -> MR2 -> QR2, or GDELT via DR1 -> QR3).
Who is affected: ml (writer; the app already shows "n/a" for a missing score); quant Q10-Q12
read s_minus / s_plus / v_pct from `scores` and would need to skip missing values.
Urgency: medium (decides whether the first real app shows V before the tone arrives).
