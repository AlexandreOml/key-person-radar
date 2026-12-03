"""Person profile (Figma mockup): V, its volatility benchmark and the gap, S⁻ / S⁺, and the
list of shocks (dossier §12.2)."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from common import (
    cached_meta,
    confidence_badge,
    fmt_gap,
    fmt_score,
    gap_reading,
    load_all,
    page_header,
    v_reading,
)
from ui import avatar, card, esc, html_block, pill


def fmt_pct(value) -> str:
    return "n/a" if value != value else f"{value:.1f}%"

st.set_page_config(page_title="Person · Key-Person Risk Radar", layout="wide")
data = load_all()
scores = data["scores_named"]
events = data["events"]

persons = scores[["person_id", "person_name"]].drop_duplicates().sort_values("person_name")
names = dict(zip(persons["person_id"], persons["person_name"], strict=True))
chosen = st.session_state.get("person_id")  # set by the carousel of the home page
default_id = chosen if chosen in names else ("jensen_huang" if "jensen_huang" in names
                                             else next(iter(names)))
person_id = st.sidebar.selectbox("Person", list(names), index=list(names).index(default_id),
                                 format_func=names.get)
st.session_state["person_id"] = person_id

rows = scores[scores["person_id"] == person_id].sort_values("year")
year = st.sidebar.selectbox("Year", rows["year"].tolist()[::-1])
r = rows[rows["year"] == year].iloc[0]
meta = cached_meta()
calib = meta.get("v_calibration", {})

page_header(names[person_id])
# n_events counts the signed shocks (with a measured tone) behind S- / S+; show the total too.
window = (year - 2, year)
mine_window = events[(events["person_id"] == person_id) & ~events["excluded"]
                     & events["j0"].dt.year.between(*window)]
n_total, n_signed = len(mine_window), int(r.n_events)
badge = (pill(f"Low confidence: {n_signed} signed shocks", "amber")
         if confidence_badge(n_signed) else "")
html_block(
    '<div style="display:flex;align-items:center;gap:18px;margin:4px 0 14px">'
    f'{avatar(r.person_name, 64, centered=False)}<div><div class="kpr-muted">'
    f'{esc(r.role)} and '
    f'{esc(r.company_name)} · {year} · {n_total} shocks in {window[0]}–{window[1]}</div>'
    f'<div style="margin-top:6px">{badge}</div></div></div>'
)
st.info(v_reading(meta))


def interval(lo, hi, unit="%") -> str:
    if lo != lo or hi != hi:
        return "interval n/a"
    return f"90% interval {lo:.1f}–{hi:.1f}{unit}"


calib_txt = (f"Calibrated on {calib['departures']} departures"
             if calib.get("departures") is not None else "")
vol_txt = ("" if "vol_ann" not in r.index or r.vol_ann != r.vol_ann
           else f" · annual volatility {100 * r.vol_ann:.0f}%")
gap_txt = gap_reading(r.gap_lo, r.gap_hi).replace(
    "not distinguishable from volatility alone", "not distinguishable from zero")
cards = [
    ("V · stock-level estimate", fmt_pct(r.v_pct),
     f"{interval(r.v_lo, r.v_hi)} · {calib_txt}", "teal"),
    ("Benchmark · volatility only", fmt_pct(r.bench_pct),
     f"{interval(r.bench_lo, r.bench_hi)}{vol_txt}", "amber"),
    ("Gap V − benchmark", fmt_gap(r.gap_pct, float("nan"), float("nan")),
     f"interval {r.gap_lo:+.1f} to {r.gap_hi:+.1f} pts · {gap_txt}"
     if r.gap_lo == r.gap_lo else gap_txt, ""),
]
for col, (label, value, sub, kind) in zip(st.columns(3), cards, strict=True):
    with col:
        html_block(card(label, value, sub, kind))

ivals = [("V", r.v_pct, r.v_lo, r.v_hi, "#2DD4BF"),
         ("Benchmark", r.bench_pct, r.bench_lo, r.bench_hi, "#F59E0B")]
fig = go.Figure()
for label, mid, lo, hi, color in ivals:
    if mid != mid:
        continue
    fig.add_trace(go.Scatter(
        x=[mid], y=[label], mode="markers", marker={"size": 14, "color": color},
        error_x={"type": "data", "symmetric": False, "color": color, "thickness": 6,
                 "array": [max(hi - mid, 0)] if hi == hi else [0],
                 "arrayminus": [max(mid - lo, 0)] if lo == lo else [0]},
        name=label, hovertemplate=f"{label} %{{x:.1f}}%<extra></extra>"))
fig.update_layout(height=200, showlegend=False, xaxis_title="% of market value (estimate)",
                  margin={"l": 10, "r": 10, "t": 10, "b": 40})
st.plotly_chart(fig, width="stretch", theme=None)

s_cards = []
for label, value, lo, hi in (("S⁻ · bad news", r.s_minus, r.s_minus_lo, r.s_minus_hi),
                             ("S⁺ · good news", r.s_plus, r.s_plus_lo, r.s_plus_hi)):
    if value != value:
        s_cards.append((label, "n/a", "Not estimable yet: no tone source for these shocks."))
    else:
        s_cards.append((label, fmt_score(value), f"interval {lo:.1f}–{hi:.1f}"))
for col, (label, value, sub) in zip(st.columns(2), s_cards, strict=True):
    with col:
        html_block(card(label, value, sub))

mine = events[(events["person_id"] == person_id) & ~events["excluded"]].sort_values("j0")
if mine.empty:
    st.info("No usable shock for this person.")
    st.stop()

st.subheader("Abnormal return against tone")
if mine["tone_rel"].isna().all():
    st.caption("No shock of this person has a measured tone yet, so this chart is empty.")
fig = px.scatter(
    mine, x="tone_rel", y="car_0_2", color="sign",
    color_discrete_map={"negative": "#d62728", "neutral": "#7f7f7f", "positive": "#2ca02c"},
    hover_data={"j0": "|%Y-%m-%d", "z_wiki": ":.1f"},
    labels={"tone_rel": "Tone relative to this person's usual press",
            "car_0_2": "Abnormal return J0 to J+2"},
)
fig.update_yaxes(tickformat=".1%")
if mine["tone_rel"].notna().any():
    st.plotly_chart(fig, width="stretch", theme=None)

st.subheader("Timeline of shocks")
fig = px.scatter(mine, x="j0", y="car_0_2", color="sign", size=mine["z_wiki"].clip(lower=1),
                 color_discrete_map={"negative": "#d62728", "neutral": "#7f7f7f",
                                     "positive": "#2ca02c"},
                 labels={"j0": "Date", "car_0_2": "Abnormal return J0 to J+2"})
fig.add_hline(y=0, line_color="grey")
fig.update_yaxes(tickformat=".1%")
st.plotly_chart(fig, width="stretch", theme=None)

st.subheader("Shocks")
st.dataframe(
    mine[["j0", "sign", "tone_rel", "z_wiki", "car_0_2", "car_pred", "split"]],
    hide_index=True,
    width="stretch",
    column_config={
        "j0": st.column_config.DateColumn("Date (J0)"),
        "tone_rel": st.column_config.NumberColumn("Tone", format="%.2f"),
        "z_wiki": st.column_config.NumberColumn("Attention z", format="%.1f"),
        "car_0_2": st.column_config.NumberColumn("Actual abnormal return", format="%.4f"),
        "car_pred": st.column_config.NumberColumn("Predicted", format="%.4f"),
    },
)
st.caption(f"Abnormal return of {r.company_name}'s stock around each event, net of the "
           "market. It describes what the stock did, not what the person caused.")
