From: ml
To: user (file outside the ownership table of PARALLEL_SESSIONS.md §3)
Need: add `.streamlit/config.toml` at the repository root with the dark theme of the Figma mockup:

```toml
[theme]
base = "dark"
primaryColor = "#2DD4BF"
backgroundColor = "#0B0F14"
secondaryBackgroundColor = "#121821"
textColor = "#E6EDF2"
font = "sans serif"
```

Why: the redesign (PR ml/app-redesign) styles the app with CSS in app/ui.py, which covers the page,
cards, alerts and charts. Streamlit's own widgets drawn from its theme (table grids, select boxes,
sliders) stay light without this file. Streamlit reads `.streamlit/config.toml` from the folder it
is started in (the repository root locally and on Streamlit Community Cloud), so it cannot live
under app/.
Urgency: low (cosmetic; the app works and stays readable without it)
