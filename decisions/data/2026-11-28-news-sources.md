Date: 2026-11-28
Session: data
Decision: gdelt_daily without BigQuery (task D8; the user chose FNSPID on 2026-11-28)
- No Google Cloud project for now, so the BigQuery GKG route of D5 is not used.
- Until 2023-12-31: FNSPID. The subset of both files (All_external.csv to June 2020,
  nasdaq_exteral_data.csv to December 2023) keeps 165,557 titles of our US tickers or naming
  one of our persons. n_articles = titles naming the person (aliases, word boundaries) per UTC
  day. FNSPID has no tone: tone columns stay missing (FinBERT tone comes from task M5).
- From 2024-01-01: the GDELT DOC 2.0 API (public, no key, one request every 5 s or more,
  history from 2017), daily article counts (`timelinevolraw`) and average tone
  (`timelinetone`) per person, exact-phrase OR query on up to three aliases. Without it the
  test period 2024-2025 would have no news signal at all, since FNSPID ends in 2023. To keep
  the request count reasonable under the API's rate limit, only persons in office in
  2024-2025 who pass the views filter are collected (48 persons, `--only-needed`).
- tone_neg_share and tone_std are missing on this route (neither source gives them).
- The two sources count on very different scales (FNSPID: financial titles naming the
  person; DOC: all online news). The panel (D11) leaves z_news and tone_rel missing for
  65 days after 2024-01-01 so that the switch does not create fake news shocks.
- Limit, measured: FNSPID names persons rarely. Only 4,996 person-days (2007-2023) have at
  least one title, 18 of 110 persons have 50 titles or more, and Warren Buffett alone has
  5,966. Before 2024 the "z_news > 2 and >= 3 articles" shock rule (§7.2) will therefore
  rarely be met except for a handful of persons. Extending the DOC API back to 2017
  (doc_api_start: "2017-01-01", ~950 more requests, about 3-4 hours) would give a usable news
  signal for 2017-2023; this is proposed to the user, not done.
- Status on 2026-11-29: the DOC API refused every request from this machine (HTTP 429, an
  IP-level block after the first bursts), so only 13 of ~192 answers are cached. gdelt_daily
  is therefore built from FNSPID alone and stops on 2023-12-31 (no zeros are invented for
  2024-2025): 493,020 rows, 135 persons; 3,775 person-days with at least one title, 732 with
  three or more. The DOC collection resumes from its cache (fixed 15 s pace, one-minute wait
  after a 429) and gdelt_daily is rebuilt once it is complete.
Why: dossier §5.3, §5.7, §6.4, §7.2, §8.3; user's answer of 2026-11-28.
