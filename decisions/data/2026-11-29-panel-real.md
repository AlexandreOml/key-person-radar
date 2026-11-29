Date: 2026-11-29
Session: data
Decision: first real-data run of cleaning (D10) and panel (D11), and three adjustments
- Trends filter off (`selection.use_trends_filter: false`). The ratios of trends_ratio are
  unusable as a filter: Google Trends gives integers 0-100, so a person searched 50 times
  less than the company reads 0 most weeks (median ratio 0 for Jensen Huang, Satya Nadella,
  Lisa Su, Carlos Ghosn), while companies whose term fell back to plain text ("Apple Inc.")
  give inflated ratios (Tim Cook 7, Mark Zuckerberg 13.5). Applied as is, the 0.10 rule kept
  14 of 134 persons and dropped Jensen Huang, whom dossier §4.4 expects to keep. The views
  filter (>= 200 median daily views during mandates) stays: 68 of 135 persons kept.
- Robot-spike rule only where the news source can judge (`cleaning.min_news_share: 0.20`):
  on the dates covered by gdelt_daily, and for persons with articles on at least 20 % of
  those days. With FNSPID's sparse titles the first run flagged 3,949 "robot" spikes, most of
  them real attention shocks with no title to confirm them; wiki_views was rebuilt from the
  raw cache and the rule now removes 14 spikes.
- News source break: z_news and tone_rel are missing for 65 days after 2024-01-01, when
  gdelt_daily switches from FNSPID to the GDELT DOC API (not collected yet, see the D8 note).
Result (2026-11-29 13:50): processed/panel/panel.parquet, 127,923 rows, 68 persons,
42 companies, 2014-01-02 .. 2025-12-31, sessions from kpr.utils.calendar (Q1).
Coverage: views 88 %, z_wiki 87 %, ret 91 %, z_news 19 % (no news after 2023 yet), tone_rel
0 % (FNSPID has no tone). Days meeting the §7.2 rule (z_wiki > 3, z_news > 2, >= 3 articles):
37, for 12 persons (Warren Buffett 18, Elon Musk 8): far from the S2 gate of 1,500 usable
shocks. The bottleneck is the news source, not the attention signal (z_wiki > 3 on 5,267
person-days).
Why: dossier §4.4, §6.4, §6.6, §7.1, §7.2.
Alternatives considered: keeping the Trends filter with a lower threshold (rejected: the
quantisation makes any threshold arbitrary); turning the robot rule off entirely (rejected:
it still helps where news is dense, e.g. with the DOC API).
