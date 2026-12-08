# Handoff: state of the project and how to take over

Written 2026-12-08 evening, updated 2026-12-09 night by the planning session, for a teammate who takes over.
Defense: **Friday 2026-12-11**. Everything below is on `main` unless said otherwise.

## 1. Where we are

| Item | State |
| --- | --- |
| `main` | All PRs up to #111 merged, CI green. The final docs (`docs/final/01-03`, tasks D13, Q13, M14) are written overnight on 2026-12-09 and merged when green. |
| Tags | **`v0.4-fallback-sans-ton`** (= `2f929f9`): older safety copy. Never move or delete it. **`v0.4-S4`**: the frozen version for the defense, set by the planning session overnight on 2026-12-09 (user decision) once the final docs are merged and the full check is green. Run `git tag -n` to see it. |
| Tone | **None.** On 2026-12-09 the user decided to keep the BigQuery credits: no GDELT years beyond the 2022 test. 2022 is reported as a feasibility result only (`decisions/data/2026-12-08-gdelt-2022-feasibility.md`). Tone is future work. |
| App | Streamlit app, dark theme. 64 persons, 43 companies, 405 person-years, 1,284 shocks shown (train, validation and 3 reserved events; the 2024-2025 test years stay hidden until M12). Pages: Home carousel and search, All estimates, Leader grid, Company, Person, Compare, Shock explorer (with shock context), Case study Nvidia 2026, Methodology. Not deployed yet: follow `docs/deploy.md` (repo owner, about 10 min). |
| Main result | Mean abs. SCAR[0,2] per company: **0.85** on attention shocks vs **0.73** on random dates, gap 0.12 (95 % company-bootstrap CI 0.04 to 0.20), two-sided p = 0.005, 43 companies, train + validation only. Source: `decisions/quant/2026-12-09-events-final.md`. **Association, not causation.** |
| Placebos | Random dates: clear (above). Wrong company: clear, gap 0.13 [0.06, 0.21]. **Celebrities: not distinguishable at [0,2]** (gap 0.07 [-0.04, 0.18], p = 0.13); it holds only at [0,1], which is a secondary observation, not the headline. Say this plainly at the defense. |
| Events | 1,632 kept attention shocks (956 train, 325 validation, the rest test or reserved); 347 excluded because they fall in an earnings window (EU earnings dates rebuilt in #108). |
| V | Implied share of value, median 5.98 % (lambda 2.95). It mostly follows the stock's volatility, so the app shows it next to a volatility-only benchmark and never ranks people. H3: the founder and media gaps in V vanish once volatility is controlled. H4: V is stable year to year (0.95). H5 (Huang vs Pouyanne): intervals overlap every year, no conclusion (`decisions/quant/2026-12-09-h5-hypotheses.md`). |
| S- / S+ and H2 | **Not estimable**: no tone, and only 14 negative / 4 positive signed events. The app says so wherever S used to appear. |
| Data store | Lives **outside the repo**, on Martin's PC (`KPR_DATA_DIR`, `C:\dev\kpr-data-store`). Not on GitHub (rule: never commit data). A teammate on another machine can run tests on fixtures (`$env:KPR_USE_FIXTURES = "1"`) and work on the code, docs and app, but not rerun the real pipeline. |

## 2. What was decided on 2026-12-09

1. No more BigQuery years: the study is final **without tone**.
2. Final rebuild done in order: data (EU earnings + panel, #108), quant (events, placebos, Q9, SCAR, #109),
   ml (scores + app export, #111), quant (H5, #110).
3. Final docs written overnight, then tag `v0.4-S4` on `main` (user decision, overnight).

## 3. What is still open

- **M12 GO** (opening the 2024-2025 test split): once, and only when all three agree. It is written by the
  user in `coordination/inbox/ml/`. The planning session leaves a draft of the GO text for the user. After
  M12: test results, and the Q12 verdict on the Nvidia 2026 case (`--after-m12-go`).
- **Deployment** on Streamlit Community Cloud (`docs/deploy.md`), then the "Live app" link in the README.
- **Brian Niccol**: his naive score stays missing (not 0); a data note is filed.

## 4. Team split until the defense (Friday 2026-12-11)

**Wednesday 2026-12-09 at 20:00, all three together:** check the frozen version `v0.4-S4`, then decide the
M12 GO. If all three agree, M12 runs Thursday morning. M12 runs once.

| Who | Tasks |
| --- | --- |
| **Martin** (PC and repo) | Keep the PC on until Thursday; Wednesday 20:00: M12 GO with the team; deploy the app on Streamlit Community Cloud (`docs/deploy.md`) and test the link on 4G; animated README capture with the final numbers. |
| **Nhu** (data, context, report) | Ask the supervisor for the report format and the defense time; check the 5 low-confidence mandates (Phong Le, Fernandez, Blum, Auchincloss, Howle); Nvidia 2026 case sources; report chapters Context, Data, Limitations, then final assembly and English proofreading; about 6 slides (question, Nvidia hook, data, limits); the 10 likely jury questions with answers (appendix C of the dossier). |
| **Alexandre** (method, results, follow-up) | Report chapters Method, Results, Validation (baselines, placebos including the celebrity result, natural experiments); about 6 slides (method in one diagram, results vs baseline, app demo). |
| **All three** | Thursday evening: timed rehearsal, each presents their part; everyone must be able to explain the whole project; the report is read by everyone by Thursday evening at the latest. |

Merging rule for forks: rebase on the current `main` before merging (see #93 and #98).

## 5. Rules (unchanged, see `CLAUDE.md` and `PARALLEL_SESSIONS.md`)

- One branch and one PR per task from `origin/main`; only edit files your session owns.
- Contracts frozen (`src/kpr/schemas.py`, `src/kpr/utils/io.py`, `src/kpr/cli.py`): contract PR only.
- Merge only when `ruff check .`, the full `pytest` and CI are green. The planning session may merge on that
  rule (user decision of 2026-12-08), **except contract PRs and M12**.
- Test split 2024-2025 stays closed until the user's written M12 GO in `coordination/inbox/ml/`.
- Never commit data, `.env` or keys. Never move the tag `v0.4-fallback-sans-ton`.
- A PR from a fork must be rebased on the current `main` first: #93 overwrote `config/earnings_manual.csv`
  with an old copy and dropped the Kering dates (restored by #98).

## 6. How to resume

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

## 7. Still to do for the defense

- Final report in English (owners above). `docs/final/01-03` (tasks D13, Q13, M14, written 2026-12-09) give its base; their test-period numbers stay "pending M12".
- About 12 slides: question, Nvidia hook, method in one diagram, results vs baseline, natural experiments,
  app demo, limits; plus the 10 likely jury questions (appendix C of the dossier).
- README "Live app" link once the app is deployed, and an animated capture.
