Date: 2026-11-29
Session: quant
Decision: relaxed detection thresholds are counted for the user to choose; the defaults of quant.yaml stay unchanged
- Asked after the first real run (26 shocks, 15 usable, see 2026-11-29-real-events.md). `python -m kpr.validation.threshold_scan` re-runs the events pipeline for each threshold set and reports counts only (no CAR, so the test split stays closed). Output: processed/validation/threshold_scan.csv. To allow the scan, `shocks.z_news_min: null` drops the news-spike condition and `shocks.min_articles: null` drops the article count; the defaults keep both.
- Counts on the real panel (usable = after every filter of §7.4; earnings is always the largest filter):

| variant | z_wiki | z_news | articles | peak days | shocks | usable | train | val | test | US | EU | with news | persons | top person |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| default | > 3 | > 2 | >= 3 | 37 | 26 | 15 | 12 | 3 | 0 | 15 | 0 | 15 | 9 | Buffett 40 % |
| news_1.5_art_2 | > 3 | > 1.5 | >= 2 | 64 | 49 | 31 | 21 | 10 | 0 | 31 | 0 | 31 | 15 | Buffett 29 % |
| news_1.5_art_1 | > 3 | > 1.5 | >= 1 | 176 | 141 | 101 | 75 | 25 | 0 | 92 | 9 | 101 | 31 | Musk 14 % |
| art_1_only | > 3 | none | >= 1 | 234 | 171 | 127 | 90 | 36 | 0 | 118 | 9 | 127 | 31 | Buffett 24 % |
| no_news | > 3 | none | none | 5267 | 2190 | 1568 | 926 | 305 | 332 | 1249 | 319 | 81 | 68 | Dimon 4 % |
| wiki_2.5_news_1.5_art_2 | > 2.5 | > 1.5 | >= 2 | 74 | 54 | 35 | 25 | 10 | 0 | 34 | 1 | 35 | 17 | Buffett 29 % |
| wiki_4_no_news | > 4 | none | none | 3098 | 1495 | 1051 | 623 | 189 | 234 | 842 | 209 | 65 | 68 | Bezos 4 % |

  (Natural-experiment events are in "reserved": 1 in news_1.5_art_1 and art_1_only, 5 without news. The two no-news rows (z_wiki > 3 / > 4) also lose 107 / 83 events to company_dominant, 136 / 83 to short_history, 6 / 7 to missing_returns and 8 / 6 to the split gap.)
- What the table shows:
  1. Any variant that asks for news has no test event: the panel has no article in 2024-2025, so the binding constraint is news coverage, not the thresholds. Relaxing z_news and the article count only grows train and validation.
  2. With news, almost every event is a US company: FNSPID covers US tickers.
  3. Without news, the counts are large and balanced (68 persons, no person above 4 %, a real test split), but a shock becomes a Wikipedia attention spike: only 81 of 1568 usable events have any article, and with no tone in the panel every event is neutral in every variant, so the negative / positive comparison is out of reach until a tone source exists.
  4. Dropping the news condition also clashes with the frozen events table, whose z_news column is not nullable (z_news is missing on days without articles). Adopting it needs a contract decision by the main session (a nullable z_news, or a stated fill value), not a quant change.
- Not decided here. The choice of thresholds, the news source for 2024-2025 and a tone source belong to the user and the data session; quant re-runs Q4, Q5 and Q7 as soon as quant.yaml or the panel changes.
Why: request of 2026-11-29 relayed by the planning session (count relaxed thresholds, e.g. z_news > 1.5, at least 2 articles, no news confirmation, without changing the defaults); dossier §7.2.
