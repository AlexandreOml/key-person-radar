From: ml
To: quant
Need: in QR2 (sign fallback from finbert_net), use only headlines dated on or before the shock
day (date_utc), never the day after.
Why: `headlines` (DR2) holds titles one day before, on and one day after each shock day
(101 / 156 / 105 rows within one day of a kept event). `headlines_tone` is aggregated per
(person, day), so a fallback that takes the nearest headline day, or day + 1, would read
news published after the shock: look-ahead. `kpr.build.features` joins on the shock day only.
Coverage for reference: 81 of 1,568 kept events have headlines on their shock day (0 in test).
Urgency: medium (before QR2 runs)
