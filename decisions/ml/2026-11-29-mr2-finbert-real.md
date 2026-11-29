Date: 2026-11-29
Session: ml
Decision: FinBERT tone of the real headlines (task MR2) is written to `headlines_tone` as is,
and only the shock day's tone enters the features.
Run: 540 FNSPID headlines (538 distinct ids), 34 persons, 247 person-days; all already name
their person (the data session filtered them), CPU, 52 s, about 1 GB of memory.
headlines_tone: 247 person-days, finbert_net mean -0.04, median 0.01, sd 0.32.
Coverage: 81 of the 1,568 kept events have headlines on their shock day (train 54, validation
26, test 0, reserved 1). Headlines sit one day before, on, or one day after the shock day
(101 / 156 / 105 rows within one day of a kept event).
Checks by eye: clear cases are right (Jamie Dimon "trading sales will be down ~20%" -0.97;
Tim Cook "improving year-over-year performances" +0.94). Two weaknesses: some FNSPID titles
are truncated ("Guru Fundament"), and some are about the company or the market rather than
the person (a Deere market-weakness title attached to Warren Buffett). The dossier's manual
annotation of 50 titles per member (§8.4) is the right check before relying on it.
Rule: `kpr.build.features` joins finbert_net on (person, shock day) only, so a headline
published after the shock day never becomes a feature (no look-ahead). The sign fallback of
QR2 needs the same care: note left in coordination/inbox/quant/2026-11-29-ml-headlines-lag.md.
S- and S+ still use tone_rel only (rule of 2026-11-29-s-minus-s-plus-reporting.md); whether
finbert_net counts as a tone for signed events is decided in MR3, after QR2.
Why: dossier §8.3 (FinBERT on titles, batches of 32, mean probabilities and net score), §9.2
(nothing later than J0), PARALLEL_SESSIONS.md §12.1 MR2.
