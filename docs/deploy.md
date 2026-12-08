# Deploying the app on Streamlit Community Cloud

The app is a showcase: it reads the precomputed files of `app/data/` and computes nothing heavy
(dossier §12.3). It needs **no API key, no secret and no database**, so the free Community Cloud
plan is enough. The steps below are for the repository owner, who does them once by hand; the ml
session prepared and checked everything the deployment reads (see "What was checked").

## What Community Cloud will use

| Item | Value in this repository |
| --- | --- |
| Repository | `MartinPosquier/key-person-radar` (public) |
| Branch | `main` |
| Main file path (entrypoint) | `app/Home.py` |
| Dependencies | `app/requirements.txt`: Streamlit, Plotly, pandas, pyarrow only |
| Theme | `.streamlit/config.toml` at the repository root (dark theme) |
| Data | `app/data/*.parquet` and `meta.json`, committed (2.0 MB) |
| Python | 3.12 (the project's version, also Community Cloud's default) |
| Secrets | none |

Two facts from the Community Cloud documentation make this layout work:

- **Dependencies.** Community Cloud looks for a dependency file in the entrypoint's folder first,
  then at the repository root. It therefore installs `app/requirements.txt` and never the root
  `requirements.txt`, which pulls in torch, transformers and the whole ML stack (several GB).
- **Working folder.** The app runs from the repository root, so `.streamlit/config.toml` must
  stay at the root (it does), and the pages import their helpers (`common`, `ui`, `names`,
  `grid`) from `app/`, the entrypoint's folder.

## Steps (owner, about 10 minutes)

### 1. Create the Community Cloud account

1. Open <https://share.streamlit.io> and choose **Continue with GitHub**. Signing in with Google
   or with an email code also works, but you then still have to connect GitHub.
2. Authorise the **Streamlit** OAuth application on GitHub. For a public repository, the default
   permissions are enough: do **not** grant the extra access to private repositories.
3. To deploy, you need **admin** rights on the repository. You have them, since you own it.

### 2. Create the app

1. In the workspace, click **Create app** (top right), then **Yup, I have an app**.
2. Fill in:
   - **Repository:** `MartinPosquier/key-person-radar`
   - **Branch:** `main`
   - **Main file path:** `app/Home.py` (exactly this; the root has no entrypoint)
   - **App URL** (optional): a subdomain such as `key-person-radar.streamlit.app`, if it is free.
3. Open **Advanced settings**:
   - **Python version:** 3.12.
   - **Secrets:** leave empty.
   - Click **Save**.
4. Click **Deploy**. The first build installs the four libraries of `app/requirements.txt` and
   takes a few minutes. The log on the right should show `app/requirements.txt` and never torch.

### 3. Check the live app

- [ ] Every page in the menu opens without an error: Home, All estimates, Leader grid, Company,
      Person, Compare, Shock explorer, Case study Nvidia 2026, Methodology.
- [ ] The amber pill "Research project. Not investment advice." is at the top of every page.
- [ ] Home shows 62 persons, 41 companies and the period 2015–2023. No 2024–2025 figure appears
      anywhere: the test years stay closed until M12.
- [ ] The pages are dark, except **Leader grid**, which is white.
- [ ] On Leader grid, "New game", then a question, then a tile click opens the Person page.

### 4. Afterwards

- Send the public URL to the ml session (or to `coordination/inbox/ml/`). It goes into the
  README ("Live app") and into `docs/final` (tasks M13 and M14).
- **Updates are automatic.** Every push to `main` redeploys the app, and a change to the
  dependencies is installed within a few minutes. Community Cloud accepts at most five updates
  per minute from GitHub.
- **Data refresh:** run `python -m kpr.scores.export_app …` (see `app/README.md`), then commit
  `app/data/` and push.
- An app nobody visits for a while goes to sleep. The first visitor then sees a button to wake it
  up, and it restarts in under a minute.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| The build installs torch or fails on `transformers` | The main file path is not `app/Home.py`, so the root `requirements.txt` was used. Fix the path in the app settings. |
| `ModuleNotFoundError: common` (or `ui`, `names`, `grid`) | Same cause: the entrypoint must be `app/Home.py`, so that `app/` is on the import path. |
| Every page is light, or Streamlit widgets look grey | `.streamlit/config.toml` is missing at the repository root. |
| "app/data/… is missing" on every page | `app/data/*.parquet` were not committed. `.gitignore` allows them through `!app/data/*.parquet`. |
| A page shows "Demo mode" | `app/data/meta.json` comes from the synthetic demo. Re-run the real export and commit it. |

## What was checked (ml session, 2026-12-08)

- **Clean install of `app/requirements.txt` only,** in a fresh Python 3.12 virtual environment,
  just as Community Cloud does. Versions resolved: Streamlit 1.68.0, Plotly 7.2.0, pandas 2.3.3,
  pyarrow 26.0.1, numpy 2.5.5. No `kpr` package and no ML library are installed.
- With that environment, from the repository root, every page (including Leader grid from PR #89)
  rendered without an exception and with the disclaimer (Streamlit AppTest). A full game of the
  Leader grid ran end to end. A real `streamlit run app/Home.py`, checked with screenshots, drew
  the Home charts and the light grid correctly.
- The app imports only `streamlit`, `plotly`, `pandas` (+ `pyarrow` to read parquet) and the
  standard library.
- Size: `app/data` is 2.0 MB on disk and about 16.5 MB in memory once loaded (`daily` holds
  106,842 rows). The whole repository is 5.8 MB. No limit is close.
- `app/requirements.txt`: the Streamlit floor is raised from 1.50 to 1.67, because the Leader
  grid uses horizontal containers, `st.space` and typed popovers, tested on 1.67 and 1.68. Plotly
  is capped below 8.
