"""Home page (Figma mockup): hook, person carousel, key figures, what we found, V vs volatility.

V is a stock-level estimate and persons are not ranked: the carousel is in alphabetical order
of surname (user choice of 2026-12-02, decisions/ml/2026-12-02-v-and-volatility-benchmark.md).

Run: streamlit run app/Home.py
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st
from common import (
    association_text,
    cached_meta,
    gap_reading,
    latest_year,
    load_all,
    page_header,
    person_label,
)
from ui import (
    card_grid,
    carousel_html,
    carousel_people,
    carousel_window,
    dots_html,
    esc,
    html_block,
)

st.set_page_config(page_title="Key-Person Risk Radar", page_icon="📡", layout="wide")

data = load_all()
meta = cached_meta()
scores = data["scores_named"]
n_persons, n_companies = scores["person_id"].nunique(), scores["company_id"].nunique()
y0, y1 = int(scores["year"].min()), int(scores["year"].max())

page_header(
    "How much of a company is one person?",
    f"We follow {n_persons} CEOs, founders and chairs of {n_companies} large listed companies, "
    f"{y0}–{y1}, and measure how their stock reacts when public attention on them spikes.",
)

# ---- search: straight to a leader's page (professor's feedback, 2026-12-08) -------------------
directory = latest_year(scores).sort_values("person_name").drop_duplicates("person_id")
labels = {r.person_id: person_label(r.person_name, r.company_name, r.company_id)
          for r in directory.itertuples()}
found = st.selectbox("Search a leader or a company", list(labels), index=None,
                     format_func=labels.get, key="home_search",
                     placeholder="Type a name or a company, e.g. Huang or Nvidia")
if found is not None:
    st.session_state["person_id"] = found
    st.switch_page("pages/3_Person.py")

# ---- carousel (by surname, never sorted by V) ------------------------------------------------
people = carousel_people(scores)
if len(people):
    i = st.session_state.get("carousel_i", 0) % len(people)
    html_block(carousel_html(people, i))
    _, prev_col, open_col, next_col, _ = st.columns([1, 1, 2, 1, 1])
    if prev_col.button("‹", key="carousel_prev", width="stretch"):
        st.session_state["carousel_i"] = carousel_window(len(people), i)[0]
        st.rerun()
    if next_col.button("›", key="carousel_next", width="stretch"):
        st.session_state["carousel_i"] = carousel_window(len(people), i)[2]
        st.rerun()
    front = people.iloc[i]
    if open_col.button("Open profile", key="carousel_open", help=f"Open {front.person_name}",
                       width="stretch"):
        st.session_state["person_id"] = front.person_id
        st.switch_page("pages/3_Person.py")
    html_block(dots_html(len(people), i))
    st.caption("Carousel order is alphabetical by surname, not a ranking.")

# ---- key figures -----------------------------------------------------------------------------
kept = int((~data["events"]["excluded"].astype(bool)).sum())
cards = [
    ("Persons", f"{n_persons}", "CEOs, founders, chairs"),
    ("Companies", f"{n_companies}", "US and Europe, plus a control group"),
    ("Attention shocks kept", f"{kept:,}", "kept after filters, test years hidden"),
    ("Period", f"{y0}–{y1}", "test years kept closed"),
]
html_block(card_grid(cards))

# ---- what we found ---------------------------------------------------------------------------
stats, calib = meta.get("v_benchmark", {}), meta.get("v_calibration", {})
rho = stats.get("spearman_v_volatility")
v_line = ("V, our stock-level estimate, mostly follows the stock's volatility"
          + (f" (Spearman {rho:.2f})" if rho is not None else "")
          + (f" and its scale rests on {calib['departures']} departures"
             if calib.get("departures") is not None else "")
          + ": it is shown next to a volatility-only benchmark and never as a ranking of people.")
html_block(
    '<div class="kpr-card" style="margin-top:18px"><div class="tag">What we found</div>'
    f"<p>{esc(association_text(meta.get('association')))}</p>"
    f"<p class='kpr-muted'>{esc(v_line)}</p></div>"
)

# ---- V against volatility alone ---------------------------------------------------------------
st.subheader("Stock-level estimate V against volatility alone")
latest = latest_year(scores)
points = latest.dropna(subset=["v_pct", "bench_pct"])
if points.empty:
    st.info("The volatility benchmark is not available for this data.")
else:
    fig = go.Figure(
        go.Scatter(
            x=points["bench_pct"], y=points["v_pct"], mode="markers",
            marker={"color": "#2DD4BF"},
            text=[f"{r.company_name} ({r.year})<br>{gap_reading(r.gap_lo, r.gap_hi)}"
                  for r in points.itertuples()],
            hovertemplate="%{text}<br>volatility alone %{x:.1f}%<br>V %{y:.1f}% (estimate)"
                          "<extra></extra>",
            error_y={"type": "data", "symmetric": False, "thickness": 0.6,
                     "array": (points["v_hi"] - points["v_pct"]).clip(lower=0),
                     "arrayminus": (points["v_pct"] - points["v_lo"]).clip(lower=0)},
        )
    )
    top = float(max(points["v_pct"].max(), points["bench_pct"].max()))
    fig.add_shape(type="line", x0=0, y0=0, x1=top, y1=top,
                  line={"dash": "dash", "color": "#8B98A5"})
    fig.update_layout(xaxis_title="Predicted from volatility alone (% of market value)",
                      yaxis_title="V (estimate, 5th–95th percentile interval)", height=460)
    st.plotly_chart(fig, width="stretch", theme=None)
    above = int((points["gap_lo"] > 0).sum())
    below = int((points["gap_hi"] < 0).sum())
    st.caption(f"One point per company and tracked leader, latest year. On the dashed line, V "
               f"says nothing more than volatility. The interval of the gap lies above zero for "
               f"{above} of {len(points)} points and below zero for {below}; about 5% on each "
               "side is expected by chance.")
