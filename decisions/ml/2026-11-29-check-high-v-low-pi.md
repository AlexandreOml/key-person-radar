Date: 2026-11-29
Session: ml
Decision: the two "high V, Pi ~ 0" warnings of the first real export (§10.7) are explained; no
score is changed, and the check should compare like with like in a later update.
Facts (real data, train + validation events only, market-adjusted returns as for Pi):
| person | company | V 2023 | Pi 2023 | Pi / no-effect share: 2023 | 2021-23 | 2016-23 |
| --- | --- | --- | --- | --- | --- | --- |
| Jack Dorsey | Block (XYZ) | 10.5 % | 0.010 (2 shocks) | 0.40 | 0.70 | 0.77 |
| Michael O'Leary | Ryanair (RYA) | 8.0 % | 0.010 (3 shocks) | 0.27 | 0.93 | 1.35 |
The no-effect share is the fraction of sessions covered by the shock windows (3 sessions per
shock): what Pi would be if shock days were ordinary days.
Causes:
1. The warning compares a 3-year V with a one-year Pi. In 2023 each person had only 2-3 kept
   shocks (6-9 shock days of about 250), so a single quiet year gives Pi ~ 0.01.
2. Dorsey: Pi stays below its no-effect share at every horizon (ratio 0.4-0.8): his attention
   shocks fall on calmer-than-usual days for Block's stock. His high V comes from the |CAR|
   model's context features, not from him: Block is volatile (vol_20d 3.2 % against 2.1 % on
   average) and smaller than the average company (log market cap 24.1 against 25.8). This is
   exactly the case §10.7 asks to flag: today's V partly measures the stock, not the person.
3. O'Leary: the 2023 warning is mostly the noise of one year with 3 shocks; over 2016-2023 his
   shocks carry 1.35 times their no-effect share of Ryanair's idiosyncratic variance, a real
   but modest excess. His V is moderately lifted by Ryanair's smaller size.
Consequences: both warnings are kept visible in meta.json (honest display). Until tone exists,
V should be read as "how much the stock moves on attention days, given its volatility and
size". Proposed follow-up for the check in export_app (not done here): compute Pi on the same
3-year window as V and compare it with its no-effect share, flagging a high V when the ratio
is at or below 1. The `pi_share` column keeps the per-year definition of §3.6.
Why: request of the planning session after the MR1 export; dossier §3.6 (Pi as a model-free
guard-rail), §10.7 ("un V élevé avec un Pi quasi nul est investigué").
