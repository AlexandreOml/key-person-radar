"""Final documentation (docs/final/01-03) for the Methodology page (task M14).

Each file is rendered with its {{placeholders}} filled from docs/final/numbers/<area>.json
(README "How it is used"). A missing file, a missing or broken JSON, or a placeholder not yet
in the JSON shows "to be completed" instead of failing: the data and quant sessions write
files 01 and 02 in parallel.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parents[1] / "docs" / "final"
FILES = (  # (file, numbers area, tab label)
    ("01_data_collection_and_sorting.md", "data", "1 · Data"),
    ("02_events_and_splits.md", "quant", "2 · Events and splits"),
    ("03_feature_interpretation.md", "ml", "3 · Variables and scores"),
)
TODO = "*to be completed*"
PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")
PLACEBO_ROWS = (("random_dates", "Random dates"), ("wrong_company", "Wrong company"),
                ("unrelated_people", "Celebrities"))


def load_numbers(area: str, docs_dir: Path = DOCS_DIR) -> dict:
    """numbers/<area>.json as a dict; {} when missing or unreadable."""
    path = docs_dir / "numbers" / f"{area}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def fmt_value(value) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return TODO
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        if value.is_integer() and abs(value) >= 1:
            return f"{int(value):,}"
        return f"{value:,.0f}" if abs(value) >= 1000 else f"{value:.3g}"
    if isinstance(value, list):
        return ", ".join(map(str, value)) if value else "none"
    return str(value)


def fill(text: str, numbers: dict) -> tuple[str, int]:
    """Text with placeholders replaced, and the count of those still to complete."""
    missing = 0

    def sub(match):
        nonlocal missing
        key = match.group(1)
        if key not in numbers or numbers[key] is None:
            missing += 1
            return TODO
        return fmt_value(numbers[key])

    return PLACEHOLDER.sub(sub, text), missing


def for_readers(text: str) -> str:
    """Drop the owner note and the numbers recipe; headings two levels down."""
    text = text.split("\n## Numbers to produce", 1)[0]
    lines = [("##" + ln) if ln.startswith("#") else ln  # under the page's own headings
             for ln in text.splitlines() if not ln.startswith("> ")]
    return "\n".join(lines).strip() + "\n"


def load_doc(name: str, area: str, docs_dir: Path = DOCS_DIR) -> tuple[str | None, int]:
    """Rendered markdown of one file (None if the file is missing) and its missing count."""
    path = docs_dir / name
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return None, 0
    return fill(for_readers(raw), load_numbers(area, docs_dir))


def placebo_rows(numbers: dict) -> list[dict]:
    """One row per placebo of the headline (window J0 to J+2), from numbers/ml.json."""
    rows = []
    for key, label in PLACEBO_ROWS:
        p = f"placebo_{key}"
        if f"{p}_gap" not in numbers:
            continue
        rows.append({
            "Compared with": label,
            "Real shocks": round(numbers[f"{p}_real"], 2),
            "Placebo": round(numbers[f"{p}_mean"], 2),
            "Gap": round(numbers[f"{p}_gap"], 2),
            "95% interval": f"{numbers[f'{p}_lo']:.2f} to {numbers[f'{p}_hi']:.2f}",
            "p (two-sided)": round(numbers[f"{p}_p"], 3),
            "Reading": numbers.get(f"{p}_verdict", ""),
        })
    return rows


def placebo_reading(rows: list[dict]) -> str:
    """Plain reading of the placebo table, built from its verdicts (nothing typed by hand)."""
    clear = [r["Compared with"].lower() for r in rows if r["Reading"].startswith("clear")]
    blur = [r["Compared with"].lower() for r in rows if not r["Reading"].startswith("clear")]
    parts = []
    if clear:
        parts.append(f"Real shocks clearly move the stock more than {' and '.join(clear)}.")
    if blur:
        parts.append(f"They are not distinguishable from {' and '.join(blur)} at J0 to J+2, "
                     "so part of the effect may come from attention days in general rather "
                     "than from news about the company's leader.")
    parts.append("Association, not causation; p-values are nominal.")
    return " ".join(parts)
