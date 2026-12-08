# Handoff: state of the project and how to take over

Written 2026-12-08 evening by the planning session, for a teammate who takes over.
Defense: **Friday 2026-12-11**. Everything below is on `main` unless said otherwise.

## 1. Where we are

| Item | State |
| --- | --- |
| `main` | All PRs up to #99 merged, CI green, no open PR. |
| Safety copy | Git tag **`v0.4-fallback-sans-ton`** (= `2f929f9`): complete project **without tone**. Never move or delete it. |
| App | Streamlit app, dark theme, home carousel, Leader grid page (light), Person / Company / Compare / Shock explorer / Case study / Methodology. Test years 2024-2025 are hidden. Not deployed yet: follow `docs/deploy.md` (repo owner, about 10 min). |
| Main result | Mean abs. SCAR[0,2] per company: **0.84** on attention shocks vs **0.72** on random dates, gap 0.13 (95 % company-bootstrap CI 0.04 to 0.21), two-sided p = 0.003, 41 companies, train + validation only. **Association, not causation.** Fragile over [0,5]. Source: `decisions/quant/2026-12-08-scar-robustness.md`. |
| V | Implied share of value. It mostly follows the stock's volatility (Spearman about 0.71), so the app shows it next to a volatility-only benchmark and never ranks people. |
| S- / S+ | Not estimable without tone (0 events with tone so far). This is what the GDELT plan below fixes. |
| Data store | Lives **outside the repo**, on Martin's PC (`KPR_DATA_DIR`, `C:\dev\kpr-data-store`). Not on GitHub (rule: never commit data). A teammate on another machine can run tests on fixtures (`$env:KPR_USE_FIXTURES = "1"`) and work on the code, docs and app, but not rerun the real pipeline. |

## 2. Plan of the night (decided by the user on 2026-12-08)

Goal: the full version **with GDELT tone** through BigQuery, before **Wednesday 2026-12-09 20:00**.
If by then everything is not merged and green, we keep `v0.4-fallback-sans-ton` for the defense.

1. **data**: GDELT GKG through BigQuery, project `kpr-gdelt` (sandbox, no billing). Free dry run done:
   407 GB = 37 % of the 1 TiB monthly free quota (2015 to 2025, per year 24 to 61 GB). **One full pass only
   in December**: year by year, each query capped just above its dry-run estimate
   (`maximum_bytes_billed`), each year cached before the next, a cached year is never queried again
   (code in `src/kpr/collect/gdelt.py`, PR #99). Then rebuild earnings, `gdelt_daily`, clean, panel.
2. **quant**: QR3 (events with `tone_rel` and signs, news-confirmed sample as robustness), then H2 to H5,
   then Q10 to Q12. Q12 (Nvidia 2026) is merged (#95); its end-2025 score needs the test split, so it waits
   for the M12 GO (`--after-m12-go`).
3. **ml**: MR3 (models with tone, mixed model M8, S-/S+ methods A and B, V, app export).
4. **planning / integrator**: test and merge each green PR, then rerun the whole pipeline, check gates S2/S3,
   tag `v0.4-S4`, and prepare the text of the M12 GO for the user.

## 3. What is blocked right now

- **BigQuery real queries** wait for the user's approval **inside the data session** (its permission system
  refused the first real query). Nothing has been queried yet; the quota is untouched. Only the user can
  approve it there: no other session may run the queries in its place.
- **Memory on Martin's PC** (15 GB, under 1 GB free at times): quant's placebo / Q9 / SCAR rerun on the
  rebuilt panel was stopped. Close idle sessions and browser tabs, run one full `pytest` at a time, then tell
  quant "relance".
- **Decisions still open for the user**: celebrity placebo group (appendix or removed), M12 GO (once, after
  the pipeline freeze), deployment on Streamlit Community Cloud.

## 4. Rules (unchanged, see `CLAUDE.md` and `PARALLEL_SESSIONS.md`)

- One branch and one PR per task from `origin/main`; only edit files your session owns.
- Contracts frozen (`src/kpr/schemas.py`, `src/kpr/utils/io.py`, `src/kpr/cli.py`): contract PR only.
- Merge only when `ruff check .`, the full `pytest` and CI are green. The planning session may merge on that
  rule (user decision of 2026-12-08), **except contract PRs and M12**.
- Test split 2024-2025 stays closed until the user's written M12 GO in `coordination/inbox/ml/`.
- Never commit data, `.env` or keys. Never move the tag `v0.4-fallback-sans-ton`.
- A PR from a fork must be rebased on the current `main` first: #93 overwrote `config/earnings_manual.csv`
  with an old copy and dropped the Kering dates (restored by #98).

## 5. How to resume

```powershell
git clone https://github.com/MartinPosquier/key-person-radar.git
cd key-person-radar
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e . --no-deps
$env:KPR_USE_FIXTURES = "1"
ruff check .
pytest
streamlit run app/Home.py
```

Read in this order: `coordination/status/*.md` (each session's state), `coordination/inbox/` (open
requests), the newest files of `decisions/`, then `docs/deploy.md`.

## 6. Still to do for the defense (nobody owns these yet)

- Final report in English (context, data, method, results, validation, limits). `docs/final/01-03`
  (tasks D13, Q13, M14) give its base.
- About 12 slides: question, Nvidia hook, method in one diagram, results vs baseline, natural experiments,
  app demo, limits; plus the 10 likely jury questions (appendix C of the dossier).
- README "Live app" link once the app is deployed, and an animated capture.
