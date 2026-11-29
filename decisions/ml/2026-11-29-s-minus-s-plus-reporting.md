Date: 2026-11-29
Session: ml
Decision: how S- and S+ are reported while most events have no tone (task MR1,
PARALLEL_SESSIONS.md §12).
Counts today. Current events table (news-confirmed shocks): 26 events, 15 usable, 0 with a
tone, all neutral. Attention-only sample of the user's decision (quant threshold scan,
decisions/quant/2026-11-29-threshold-scan.md): 1,568 usable events, 81 with at least one
article, 0 with a tone, because the panel has no tone source yet. Signed events (events with
a measured tone) are therefore 0 of 1,568 until FinBERT (MR2, then QR2's sign fallback) or
GDELT tone (DR1, then QR3) fills them.
Rule (dossier §3.1-3.2, §7.3, §10.5, §10.7):
1. Tone stays a continuous feature (§7.3). Models train on every usable event; a missing tone
   or z_news is imputed inside each training fold (median, i.e. about neutral for tone) or
   read natively by gradient boosting. Missing news is information, not a filter.
2. S- and S+ rest on signed events only: the standard shock uses the person's own 10th / 90th
   tone percentiles over their signed events in the 3-year window (§3.1). In the scores table,
   n_events counts those signed events, so the "low confidence" badge (under 8, §10.7) and the
   shrinkage weight (§3.4) reflect the evidence behind S- and S+.
3. A person without any signed event in the window gets the percentiles of all signed events
   of the window; with n_events = 0 the shrinkage gives the peer-group value, shown as low
   confidence.
4. A 3-year window with fewer than 30 signed events (`scores.min_signed_events`) gets no S- or
   S+ at all: the percentiles and the mixed model's tone slopes are not estimable. Method B
   (mixed model) is fitted on signed events only.
5. With today's counts no S- or S+ can be published: `scores sensitivity` returns nothing, and
   `scores smoothing` logs the reason and writes no scores table. V and Pi do not need a tone,
   but the frozen scores table makes S- and S+ mandatory, so publishing V alone needs a
   contract change: request in coordination/inbox/user/2026-11-29-contract-nullable-s-scores.md.
6. When QR2 adds a sign from FinBERT, the signed events and their percentiles will use
   finbert_net where tone_rel is missing (decided in MR3, recorded here then).
Why: §3.1 defines S- and S+ through the person's own tone percentiles; §7.3 uses the discrete
sign only to describe and to compute S- and S+; §10.7 forbids a score on fewer than 8 shocks
without "low confidence". Publishing S- = S+ from a model with no tone signal would present an
attention sensitivity as a bad-news / good-news one.
Alternatives considered: treating untoned events as neutral (tone 0) for the percentiles
(rejected: it would invent a tone distribution); computing S- and S+ from the absolute CAR
(rejected: it answers "does the stock move", not "how does it react to bad vs good news").
Update (contract #60 merged: S- and S+ nullable in `scores`): every person-year with a V gets
a row; S- and S+ stay empty where they are not estimable, and the fixed 0-10 scale is not
computed (nor frozen in config/score_scale.yaml) while no S- / S+ exists, so the first real
thresholds will come from real signed events. Yearly smoothing skips a year without estimate
and continues from the last published value. The app export leaves `car_pred` empty on the
test split: showing predicted against actual there would already be an evaluation, which is
M12's (run once, with the user's written go).
