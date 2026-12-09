# 1. Data collection and sorting

> Owner: data session (task D13). Every number below is a placeholder filled from
> `numbers/data.json`, written by `scripts/data_final_numbers.py` from the real tables.

**In one sentence:** we started from {{n_candidate_persons}} candidate leaders at
{{n_companies}} companies and kept {{n_persons_final}} people whose public attention can be
measured every day, in a daily panel of {{n_panel_rows}} person-days from {{panel_first}} to
{{panel_last}}.

## 1.1 Sources

| Source | What we took | Period | Rows | Downloaded on | Limits met |
| --- | --- | --- | --- | --- | --- |
| Wikipedia Pageviews API | Daily views of people and companies (English page, local-language page for European firms, former titles of renamed pages) | {{first_wiki_views}} to {{last_wiki_views}} | {{rows_wiki_views}} | {{date_wiki_views}} | The API starts in July 2015. A page created late has no views before its creation. |
| FNSPID (financial news titles) | Daily count of titles naming the person | {{news_first}} to {{news_last}} | {{rows_gdelt_daily}} | {{date_fnspid}} | Titles only, so no tone. US tickers mostly. Nothing after 2023. |
| yfinance | Adjusted prices, S&P 500 and STOXX Europe 600, VIX | {{first_prices}} to {{last_prices}} | {{rows_prices}} | {{date_prices}} | Shares outstanding only from about 2015 |
| Wikidata + manual check | Mandates, roles, founders, birth dates | 2014 to 2025 | {{rows_mandates}} | {{date_wikidata}} | Many dates given to the year only, so {{n_mandates_checked_manual}} mandates were checked by hand |
| SEC EDGAR + yfinance + company pages | Earnings release dates | {{first_earnings}} to {{last_earnings}} | {{rows_earnings}} | {{date_earnings}} | No central source for Europe |
| Google Trends | Person / company search ratio | 2014 to 2025 | {{rows_trends_ratio}} | {{date_trends}} | Integer scale 0-100, unusable as a filter (see 1.3) |

**What changed during the project.**
- **GDELT through BigQuery was the planned news source** (dossier §5.3). It was not used:
  the Google Cloud setup came too late, and the full pass would take
  {{gdelt_total_share_quota_pct}} % of a monthly free quota ({{gdelt_total_gb}} GB). The user
  chose to keep that budget.
- **Replacement:** news counts come from FNSPID titles.
- **GDELT DOC API:** it was meant to cover 2017-2025 and was blocked by rate limits
  (HTTP 429). Its collection was stopped.
- **Consequence:**
  - no news count after {{news_last}};
  - **no tone at all** (`tone_rel` is filled on {{share_tone_rel_pct}} % of panel rows);
  - the signs of the shocks (good or bad news) cannot be measured from tone.

**A feasibility result, not a study input: one year of GDELT through BigQuery (2022).**
- **The query:** we queried one year to check that the pipeline works end to end. It cost
  {{gdelt2022_gb}} GB, {{gdelt2022_share_quota_pct}} % of the monthly free quota, and
  returned {{gdelt2022_rows}} person-days for {{gdelt2022_persons}} people.
- **Shocks it could sign:** of the {{gdelt2022_kept_shocks}} shocks kept in 2022,
  - {{gdelt2022_shocks_with_articles}} have GDELT articles that day;
  - {{gdelt2022_shocks_tone_ready}} have at least {{param_min_articles_for_tone}} articles,
    enough for a tone.
- **Panel coverage:** built in memory and never used by the study, a 2022 panel would have
  a tone on {{gdelt2022_tone_rel_pct}} % of its rows from April 2022. The panel used has
  {{share_tone_rel_pct}} %.
- **What is left:** the other years would cost about {{gdelt_remaining_gb}} GB. This is
  future work.
- **Not in any table:** this year feeds no table, model or score of the study.

## 1.2 Universe of companies

The 60 companies are those of dossier §4.2. Media-exposed leaders are where key-person risk
is expected. The control group has low-profile leaders and checks that the method finds
little where little is expected.

| Group | Companies | Why this group exists |
| --- | --- | --- |
| Media-exposed leaders | {{n_companies_media}} | Where key-person risk is expected |
| Low-profile leaders (control) | {{n_companies_control}} | Checks that the method finds little where little is expected |
| US / Europe | {{n_companies_us}} / {{n_companies_eu}} | US firms are measured against the S&P 500, European firms against the STOXX Europe 600 |
| Listed after 2015 (shorter history) | {{n_companies_late_listing}} | Recent listings such as Palantir, Coinbase or Airbnb |

**Survivorship.**
- **What is missing:** only companies still listed today are included. Famous cases such
  as Wirecard, Credit Suisse or Twitter are not in the sample.
- **Likely bias:** the scores probably understate key-person risk. The worst failures of a
  leader can end with the company leaving the market, and those cases are missing here.

## 1.3 How we chose the people we follow

| Step | Rule (dossier §4.4) | People left | Removed |
| --- | --- | --- | --- |
| 0. Candidates | Every CEO in office in 2014-2025, plus founders and executive chairs named in the dossier ({{n_candidate_mandates}} mandates) | {{n_candidate_persons}} | |
| 1. Relative attention | Google Trends ratio person / company ≥ {{param_min_trends_ratio}} (filter **{{param_use_trends_filter}}**) | {{n_after_trends}} | {{n_removed_trends}} |
| 2. Wikipedia volume | Median daily views during the mandates ≥ {{param_min_median_views}} | {{n_after_views}} | {{n_removed_views}} |
| 3. Enough shocks | At least {{param_min_shocks}} usable shocks (reported, not applied) | {{n_after_shocks}} | {{n_removed_shocks}} |
| 4. Manual check | Homonyms, wrong mandate dates | {{n_persons_final}} | {{n_removed_manual}} |

**Why step 1 is off.**
- Google Trends gives integers from 0 to 100, so a person searched 50 times less than their
  company reads 0 most weeks.
- Applied as written, the rule dropped leaders the dossier expects to keep, such as Jensen
  Huang.
- Companies whose search term fell back to plain text gave inflated ratios.

**Step 2 removes the most people.**
- **Where they come from:** {{n_removed_views}} people fall under the threshold,
  {{n_removed_views_eu}} of them at European companies and {{n_removed_views_us}} at US
  ones.
- **No views at all:** {{n_removed_views_no_data}} of them had no page, or a page created
  only after their mandate.
- **The exemption:** {{n_views_exempt}} person is kept despite the threshold, by an explicit
  decision. Patrick Pouyanné (TotalEnergies) is the counterpart of Jensen Huang in
  hypothesis H5.
- **Missing days:** views before a page exists are left missing, never counted as zero, so
  a late page does not pull a median down.

**Step 3 is not a filter in this pipeline.**
- {{n_final_with_min_shocks}} of the {{n_persons_final}} people have at least
  {{param_min_shocks}} kept shocks.
- The other {{n_final_below_min_shocks}} stay in the panel. Their scores rest on fewer
  events and the score table reports each person's number of events.

**Step 4 corrected dates and removed nobody.** {{n_mandates_checked_manual}} mandates were
checked against Wikipedia and, for US firms, SEC 8-K filings on officer changes.

**What this means for the results:** the scores describe leaders the public pays attention
to, mostly CEOs of large US firms. They do not describe every executive. European leaders
are under-represented because their English pages draw fewer views.

**Roles kept.** A person can hold several roles over the period.
- CEO {{n_role_ceo}}, CFO {{n_role_cfo}}, chair {{n_role_chair}}, other {{n_role_other}}.
- No CFO is in the candidate list.
- **Founders:** {{n_founders}}.
- **Birth date known:** {{n_birth_date_known}} of {{n_persons_final}}. The age variable
  needs it.

## 1.4 Cleaning

| Rule (dossier §6.4) | Rows affected | What we did |
| --- | --- | --- |
| Missing pageview days in the panel | {{n_missing_views}} ({{share_missing_views_pct}} %) | Left missing, never set to zero |
| Pageview spikes with no matching press coverage (likely robots) | {{n_bot_spikes}} | Set to missing. The rule only runs where news is dense enough to tell a robot from a real shock. |
| Duplicate titles (same URL and title) | {{n_duplicate_articles}} | Removed before counting |
| Person-days with fewer than {{param_min_articles_for_tone}} titles | {{n_low_article_days}} | Tone would be left missing. FNSPID has no tone anyway. |
| Impossible daily returns (outside −80 % / +200 %) | {{n_impossible_returns}} | None found |
| Daily moves beyond ±40 % | {{n_extreme_returns_checked}} | Kept and listed for a manual look, mostly GameStop in 2021: real moves |
| Earnings dates not covered by EDGAR | {{n_earnings_manual}} | {{n_earnings_yfinance}} from yfinance, {{n_earnings_company_pages}} read on the companies' own releases, each with its source |

**Earnings dates.**
- **How they are used:** earnings days are removed from the shock sample (dossier §7.4),
  so their dates matter.
- **US firms:** dates come from SEC filings (8-K item 2.02, else 10-Q / 10-K),
  {{n_earnings_edgar}} dates.
- **European firms:** they have no central source.
  - Their dates were rebuilt at the end of the project from the companies' own releases
    and the French regulator's archive.
  - Every European company now has at least {{n_earnings_eu_min_releases}} releases.
  - European company-years with too few releases: {{n_earnings_undercount_eu_years}}.
- **What is left:** {{n_earnings_overcount_years}} company-years at US firms
  ({{earnings_overcount_companies}}) have more release dates than quarters.
  - **Why:** these firms file extra results-related 8-K filings.
  - **Effect:** a few extra days are treated as earnings days, so a few more shocks than
    necessary are removed. This errs on the cautious side.
- **In the panel:** {{n_earnings_window_sessions}} sessions ({{share_earnings_window_pct}} %)
  are flagged as near an earnings release.

**News source break.**
- **The setting:** the news configuration switches from FNSPID to the GDELT DOC API on
  {{param_doc_api_start}}.
- **What it does:** the attention z-score of news (`z_news`) is left missing for
  {{param_source_break_days}} days after that date, because two sources count articles on
  different scales.
- **The catch:** the DOC API collection never completed, so the table still holds FNSPID
  titles. The blank weeks of early 2017 remove a little usable news.
- **The result:** `z_news` is filled on {{share_z_news_pct}} % of panel rows, and
  {{share_z_news_2024_2025_pct}} % in 2024-2025.

## 1.5 Time alignment

- **The mismatch:** attention data comes per UTC day, while prices close in local time.
- **Matching rule:** a UTC day d is matched with the trading session d if the exchange is
  open, else with the next session.
- **Weekends:** when several days fall on one session, as on a weekend, the panel keeps the
  day with the strongest attention, so a Saturday shock shows up on Monday.
- **News after the close:** the 3-day window [J0, J+2] absorbs news released after the
  close (dossier §6.5).

## 1.6 The daily panel

**Size:** the panel has one row per (person, trading day): {{n_panel_rows}} rows,
{{n_panel_persons}} people, {{n_panel_companies}} companies and {{n_trading_days}} trading
days.

**Coverage:**
- Views are present on {{share_views_pct}} % of rows, the attention z-score on
  {{share_z_wiki_pct}} % and the daily return on {{share_ret_pct}} %.
- Rows with attention and return together: {{share_panel_attention_return_pct}} %.
- Rows with attention, tone and return together: {{share_panel_complete_pct}} %, because
  there is no tone.

**Test period (2024-2025):** {{n_panel_rows_test}} rows for {{n_panel_persons_test}}
people. Only its size is given here. Results on it are reported once, after the final test
run.

**Limits to keep in mind.**
- **Attention is measured, its cause is not.** A spike in views says the public looked the
  person up, not why.
- **The sign of a shock comes from elsewhere:** without tone it comes from the FinBERT tone
  of the shock day's headlines where titles exist, and is otherwise unknown.

## Numbers to produce (`scripts/data_final_numbers.py` → `numbers/data.json`)

| Placeholder | Meaning | Source |
| --- | --- | --- |
| `n_companies`, `n_companies_media`, `n_companies_control`, `n_companies_us`, `n_companies_eu` | Universe counts | `config/universe.yaml` |
| `n_companies_late_listing` | First price after 2015-01-01 | `prices`, first date per company |
| `n_candidate_persons`, `n_candidate_mandates`, `n_mandates_checked_manual` | Candidates before any filter | `config/persons.yaml` |
| `n_after_*`, `n_removed_*`, `n_views_exempt`, `n_persons_final` | Selection funnel | `raw/quality/selection.csv` (selection log of `build/panel.py`) |
| `n_final_with_min_shocks`, `n_final_below_min_shocks` | Final people with / without enough kept shocks | `processed/events`, events not excluded |
| `param_*` | Thresholds actually used | `config/params/data.yaml` |
| `n_role_*`, `n_founders`, `n_birth_date_known` | Final people | `config/persons.yaml` restricted to final people and the study period |
| `rows_*`, `first_*`, `last_*`, `news_first`, `news_last` | Rows and dates per interim table | `interim/*.parquet` |
| `date_*` | Last collection day | `raw/<source>/_collection_log.jsonl` |
| `n_missing_views`, `share_missing_views_pct` | Missing views in the panel | `processed/panel` |
| `n_bot_spikes`, `n_impossible_returns`, `n_extreme_returns_checked` | Cleaning counts | `raw/quality/quality_report.md` (cleaning log of `build/clean.py`) |
| `n_duplicate_articles` | Duplicate titles removed | `raw/fnspid/` subsets before and after deduplication |
| `n_low_article_days` | Person-days with 1 or 2 titles | `gdelt_daily` |
| `n_earnings_*`, `earnings_overcount_companies` | Earnings sources and completeness | `earnings`, `kpr.collect.earnings.incomplete_years` |
| `share_z_news_*`, `share_tone_rel_pct`, `share_panel_with_article_pct` | News coverage of the panel | `processed/panel` |
| `n_panel_*`, `n_trading_days`, `panel_first`, `panel_last`, `share_*_pct`, `n_earnings_window_sessions` | Panel size and coverage | `processed/panel/panel.parquet` |
| `n_panel_rows_test`, `n_panel_persons_test` | Test period size (2024-2025), no outcome | `processed/panel` |
| `gdelt_total_*`, `gdelt_remaining_gb`, `gdelt2022_*` | BigQuery dry run and the 2022 feasibility test | `raw/gdelt/_collection_log.jsonl`, `raw/gdelt/2022.parquet`, `processed/events`, in-memory 2022 panel |
