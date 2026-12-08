"""Look and feel of the app (Figma mockup "Key-Person Risk Radar", dark theme), plus the
person carousel logic.

Owner: ml session. Only presentation lives here: every number comes from app/data/ through
common.py, and no text attributes a share of value to a person or ranks people (user choice of
2026-12-02, decisions/ml/2026-12-02-v-and-volatility-benchmark.md).
"""

from __future__ import annotations

import html

import pandas as pd
from names import sort_by_surname

COLORS = {
    "bg": "#0B0F14", "surface": "#121821", "surface2": "#1B232E", "border": "#232D3B",
    "text": "#E6EDF2", "muted": "#8B98A5", "teal": "#2DD4BF", "teal_dark": "#0F3D3B",
    "amber": "#F59E0B",
}

# Result of the quant session, not computed by the app: decisions/quant/2026-11-30-scar-variant.md
# (mean |SCAR| per company, 41 companies, real shocks against random dates, paired Wilcoxon,
# nominal p-value).
ASSOCIATION = {"real": 0.84, "random_dates": 0.74, "p_value": 0.006, "companies": 41}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root {{ --bg:{bg}; --surface:{surface}; --surface2:{surface2}; --border:{border};
  --text:{text}; --muted:{muted}; --teal:{teal}; --teal-dark:{teal_dark}; --amber:{amber}; }}
.stApp, [data-testid="stAppViewContainer"] {{ background: var(--bg); color: var(--text);
  font-family: 'Inter', sans-serif; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: var(--surface); border-right: 1px solid var(--border); }}
h1, h2, h3, h4, p, li, label, .stMarkdown {{ color: var(--text);
  font-family: 'Inter', sans-serif; }}
[data-testid="stCaptionContainer"], .kpr-muted {{ color: var(--muted) !important; }}
.kpr-pill {{ display:inline-block; padding:4px 12px; border-radius:999px; font-size:0.8rem;
  font-weight:600; border:1px solid; }}
.kpr-pill.amber {{ color: var(--amber); border-color: rgba(245,158,11,.45);
  background: rgba(245,158,11,.10); }}
.kpr-pill.teal {{ color: var(--teal); border-color: rgba(45,212,191,.45);
  background: rgba(45,212,191,.10); }}
.kpr-card {{ background: var(--surface); border:1px solid var(--border); border-radius:16px;
  padding:20px 24px; height:100%; }}
.kpr-card .label {{ color: var(--muted); font-size:.8rem; text-transform:uppercase;
  letter-spacing:.04em; }}
.kpr-card .value {{ font-size:1.6rem; font-weight:700; margin:6px 0 2px; }}
.kpr-card .sub {{ color: var(--muted); font-size:.85rem; }}
.kpr-card.teal .value {{ color: var(--teal); }}
.kpr-card.amber .value {{ color: var(--amber); }}
.kpr-card .tag {{ color: var(--teal); font-weight:600; font-size:.85rem; margin-bottom:6px; }}
.kpr-avatar {{ display:flex; align-items:center; justify-content:center; border-radius:50%;
  background: var(--teal-dark); color: var(--teal); font-weight:700; margin:0 auto; }}
.kpr-carousel {{ display:flex; justify-content:center; align-items:center; gap:18px;
  padding:28px 0 18px; }}
.kpr-person {{ background: var(--surface); border:1px solid var(--border); border-radius:16px;
  flex:0 1 232px; min-width:0; min-height:272px; padding:22px 18px; text-align:center;
  opacity:.55; overflow-wrap:anywhere; box-sizing:border-box; }}
.kpr-person.left {{ transform: rotate(-5deg); }}
.kpr-person.right {{ transform: rotate(5deg); }}
.kpr-person.front {{ flex:0 1 256px; min-height:300px; opacity:1; background: var(--surface2);
  border:2px solid var(--teal); box-shadow: 0 18px 40px rgba(0,0,0,.45); }}
.kpr-person.front .kpr-pill {{ white-space:normal; }}
@media (max-width: 760px) {{ .kpr-person.left, .kpr-person.right {{ display:none; }}
  .kpr-person.front {{ flex-basis:min(320px, 100%); }} }}
.kpr-person .name {{ font-weight:700; font-size:1.05rem; margin-top:14px; }}
.kpr-person .role {{ color: var(--muted); font-size:.85rem; margin-top:4px; }}
.kpr-person .bench {{ color: var(--muted); font-size:.8rem; margin-top:8px; }}
.kpr-dots {{ text-align:center; color: var(--muted); letter-spacing:4px; font-size:.7rem; }}
.kpr-dots .on {{ color: var(--teal); }}
.kpr-step {{ text-align:center; }}
.kpr-arrow {{ display:flex; align-items:center; justify-content:center; height:100%;
  color: var(--teal); font-size:1.6rem; }}
.kpr-warn {{ border:1px solid rgba(245,158,11,.45); background: rgba(245,158,11,.06);
  border-radius:16px; padding:18px 24px; }}
.kpr-warn h4 {{ color: var(--amber); margin-top:0; }}
[data-testid="stAlert"], [data-testid="stAlertContainer"] {{
  background: var(--surface2) !important; border:1px solid var(--border); border-radius:12px; }}
[data-testid="stAlert"] p, [data-testid="stAlertContainer"] p {{ color: var(--text) !important; }}
[data-baseweb="select"] > div {{ background: var(--surface2); border-color: var(--border);
  color: var(--text); }}
[data-baseweb="select"] span, [data-baseweb="select"] div {{ color: var(--text); }}
[data-testid="stGraphVizChart"] {{ background: transparent; }}
.stButton button {{ border-radius:999px; background: var(--surface2); color: var(--text);
  border:1px solid var(--border); white-space:nowrap; }}
.stButton button p {{ color: var(--text); }}
.stButton button:hover, .stButton button:hover p {{ border-color: var(--teal);
  color: var(--teal); }}
.kpr-grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap:16px; margin-top:8px; }}
</style>
""".format(**COLORS)

PLOTLY_LAYOUT = {
    "template": "plotly_dark", "paper_bgcolor": "rgba(0,0,0,0)", "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "Inter, sans-serif", "color": COLORS["text"]},
}


def esc(text) -> str:
    return html.escape(str(text))


def apply_theme() -> None:
    """Dark theme of the mockup: CSS for the page, a matching default template for Plotly."""
    import plotly.graph_objects as go
    import plotly.io as pio
    import streamlit as st

    if "kpr" not in pio.templates:
        template = go.layout.Template(pio.templates["plotly_dark"])
        template.layout.update(**{k: v for k, v in PLOTLY_LAYOUT.items() if k != "template"})
        pio.templates["kpr"] = template
    pio.templates.default = "kpr"
    st.markdown(CSS, unsafe_allow_html=True)


def html_block(markup: str) -> None:
    import streamlit as st

    st.markdown(markup, unsafe_allow_html=True)


def pill(text: str, kind: str = "amber") -> str:
    return f'<span class="kpr-pill {kind}">{esc(text)}</span>'


def card(label: str, value: str, sub: str = "", kind: str = "") -> str:
    return (f'<div class="kpr-card {kind}"><div class="label">{esc(label)}</div>'
            f'<div class="value">{esc(value)}</div><div class="sub">{esc(sub)}</div></div>')


def card_grid(items: list[tuple[str, str, str]]) -> str:
    """Metric cards in a grid that wraps onto two rows when the page is narrow."""
    return '<div class="kpr-grid">' + "".join(card(*it) for it in items) + "</div>"


def initials(name: str) -> str:
    """Two capital initials from a display name ("Jensen Huang" -> "JH")."""
    parts = [p for p in str(name).replace("-", " ").split() if p[:1].isalpha()]
    if not parts:
        return "?"
    letters = parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")
    return letters.upper()


def avatar(name: str, size: int = 72, centered: bool = True) -> str:
    margin = "" if centered else "margin:0;flex:none;"
    return (f'<div class="kpr-avatar" style="{margin}width:{size}px;height:{size}px;'
            f'font-size:{size // 3}px">{esc(initials(name))}</div>')


# ---- carousel ---------------------------------------------------------------------------------


def carousel_people(scores_named: pd.DataFrame) -> pd.DataFrame:
    """One row per (person, company), latest year with data, in alphabetical order of surname
    (same order as the leader grid).

    Never sorted by V: the carousel is not a ranking.
    """
    rows = scores_named.dropna(subset=["v_pct"])
    if rows.empty:
        return rows
    latest = rows.loc[rows.groupby(["person_id", "company_id"])["year"].idxmax()]
    return sort_by_surname(latest, then=("company_name",)).reset_index(drop=True)


def carousel_window(n: int, index: int) -> tuple[int, int, int]:
    """(left, front, right) positions around `index`, wrapping around."""
    if n <= 0:
        raise ValueError("empty carousel")
    front = index % n
    return (front - 1) % n, front, (front + 1) % n


def person_card(row, position: str, fmt_v_short) -> str:
    """HTML card of one person; only the front card shows V and its benchmark."""
    extra = ""
    if position == "front":
        extra = (f'<div style="margin-top:14px">{pill(fmt_v_short(row), "teal")}</div>'
                 f'<div class="bench">Benchmark (volatility only) '
                 f'{esc(_pct(row.bench_pct))} · {int(row.year)}</div>')
    size = 84 if position == "front" else 72
    return (f'<div class="kpr-person {position}">{avatar(row.person_name, size)}'
            f'<div class="name">{esc(row.person_name)}</div>'
            f'<div class="role">{esc(row.role)} · {esc(row.company_name)}</div>{extra}</div>')


def _pct(value) -> str:
    return "n/a" if pd.isna(value) else f"{value:.1f}%"


def carousel_html(people: pd.DataFrame, index: int) -> str:
    left, front, right = carousel_window(len(people), index)
    def short(r):
        return f"V {_pct(r.v_pct)} · stock-level estimate"

    cards = [person_card(people.iloc[i], pos, short)
             for i, pos in ((left, "left"), (front, "front"), (right, "right"))]
    return f'<div class="kpr-carousel">{"".join(cards)}</div>'


def dots_html(n: int, index: int, shown: int = 9) -> str:
    """A short row of dots, the current position highlighted (the list wraps around)."""
    front = index % n
    start = max(0, min(front - shown // 2, n - shown))
    dots = ["<span class='on'>●</span>" if i == front else "●"
            for i in range(start, min(n, start + shown))]
    return f'<div class="kpr-dots">{" ".join(dots)}<br>{front + 1} / {n}</div>'
