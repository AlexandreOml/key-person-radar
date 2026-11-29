# Headlines on the real events (DR2 / D12)

Date: 2026-11-29. Session: data. Inputs: `events` rewritten by quant (QR1, attention-only
sample: 2,190 shocks, 1,568 kept), FNSPID subset of D8.

**Run.** `python -m kpr.collect.headlines --no-gdelt` (no BigQuery, user's choice of
2026-11-28). Target days are the UTC shock day ± 1 day of **every** event, excluded ones
included: it costs nothing and lets robustness variants that re-admit excluded events use
the same table. Only titles naming the person (aliases of `persons.yaml`) are kept.

**Result.** `headlines`: 540 titles, 34 persons, on 247 of 6,570 target days,
2015-08-09 .. 2023-12-08, all from FNSPID.
- Kept events with at least one title in their window: **119 of 1,568** (7.6 %); 119 of the
  1,234 kept events up to 2023, 0 of the 334 in 2024-2025.
- By split (kept events with a title): train 84, validation 34, reserved 1, **test 0**.
- Concentration: Warren Buffett 337 titles, Elon Musk 43, Tim Cook 21, Bob Iger 17.

**Limits.**
- FNSPID titles rarely name a person (see `2026-11-28-news-sources.md`), and it stops in
  2023. FinBERT (MR2) can therefore sign only a small share of events, and none in the test split.
- The FNSPID subset kept rows by ticker or by the aliases of 2026-11-28. Titles that name a
  person only by an alias added on 2026-11-29 ("alex karp", "mark schneider", "al kelly"),
  under another company's ticker, are missing; the effect is small.

**Proposal for 2017-2025 (needs the user's go, not launched).** The GDELT DOC API also has
an article-list mode (`mode=artlist`): up to 250 titles with URL and date for a query and a
time span. One request per kept event (person aliases, UTC day ± 1) would give real titles
for about 1,450 events from 2017 on, test split included. That is about 1,450 extra requests
at the DR1 pace (about 6 hours), after DR1 and only once the API answers again.
